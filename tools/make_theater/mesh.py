# 작은 GLB 만들기 도구: 재질별로 삼각형을 모아 한 파일로 쓴다. 좌표는 모델 m(raw/1.56)
import json, struct, io, numpy as np, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont
def png(im): b = io.BytesIO(); im.save(b, 'PNG', optimize=True); return b.getvalue()
def noise(n, base, amp, seed, blur=0):
    r = np.random.RandomState(seed); a = r.randn(n, n, 1)
    if blur: a = np.asarray(Image.fromarray(np.uint8(np.clip(a[..., 0] * 40 + 128, 0, 255))).filter(ImageFilter.GaussianBlur(blur)), float)[..., None]; a = (a - a.mean()) / (a.std() + 1e-6)
    return Image.fromarray(np.uint8(np.clip(np.array(base)[None, None] + a * amp, 0, 255)))
def tiles(n, w, h, cols, wts, seed, joint):            # 돌판 바닥(긴 판을 엇갈려 깐다)
    r = random.Random(seed); im = noise(n, (0, 0, 0), 0, seed); d = ImageDraw.Draw(im)
    for j in range(0, n, h):
        o = (j // h % 2) * w // 2
        for i in range(-w, n + w, w): c = r.choices(cols, wts)[0]; t = r.randint(-5, 5); d.rectangle((i + o, j, i + o + w - 1, j + h - 1), fill=tuple(v + t for v in c), outline=joint)
    a = np.asarray(im, float); a[:, :w // 2] = a[:, :w // 2]; return Image.fromarray(np.uint8(np.clip(a + np.random.RandomState(seed).randn(n, n, 1) * 3, 0, 255)))
def stone():
    im = Image.new('RGB', (256, 256), (86, 80, 70)); d = ImageDraw.Draw(im); r = random.Random(4); y = 0
    while y < 256:
        h = r.randint(22, 34); x = -r.randint(0, 30)
        while x < 256: w = r.randint(28, 58); t = r.randint(-16, 14); d.rounded_rectangle((x + 1, y + 1, x + w - 2, y + h - 2), 5, fill=(158 + t, 150 + t, 134 + t)); x += w
        y += h
    return im.filter(ImageFilter.GaussianBlur(.6))
def conc():
    im = noise(256, (216, 210, 198), 4, 3); d = ImageDraw.Draw(im); [d.line((0, y, 256, y), fill=(178, 171, 158)) for y in (0, 128)]; [d.line((x, 0, x, 256), fill=(174, 167, 154)) for x in (0,)]; return im
FONT = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
def text(s, w, h, bg, fg, size, sub=None):
    im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im); f = ImageFont.truetype(FONT, size, index=1); d.text((w / 2, h / 2 if not sub else h * .4), s, font=f, fill=fg, anchor='mm')
    if sub: d.text((w / 2, h * .76), sub, font=ImageFont.truetype(FONT, int(size * .42), index=1), fill=fg, anchor='mm')
    return im
def blocks(w, h, c, joint, seed, rough=5):              # 화강석 쌓기(옹벽)
    im = noise(256, c, rough, seed); d = ImageDraw.Draw(im); r = random.Random(seed)
    for j in range(0, 256, h):
        for i in range(-w, 256 + w, w): o = (j // h % 2) * w // 2 + r.randint(-5, 5); d.line((i + o, j, i + o, j + h), fill=joint, width=2)
        d.line((0, j, 256, j), fill=joint, width=2)
    return im
def bricks(c, joint, seed, w=32, h=16):
    im = Image.new('RGB', (256, 256), joint); d = ImageDraw.Draw(im); r = random.Random(seed)
    for j in range(0, 256, h):
        for i in range(-w, 256 + w, w): t = r.randint(-14, 12); o = (j // h % 2) * w // 2; d.rectangle((i + o + 1, j + 1, i + o + w - 2, j + h - 2), fill=tuple(v + t for v in c))
    return im
def flag():                                             # 널돌(모양이 제각각인 판석)
    r = np.random.RandomState(8); P = r.rand(46, 2) * 256; y, x = np.mgrid[0:256, 0:256]; D = np.min([[np.hypot((x - p[0] + a) , (y - p[1] + b)) for a in (-256, 0, 256) for b in (-256, 0, 256)] for p in P], axis=1); o = np.sort(D, 0); k = np.argmin(D, 0); t = r.randint(-16, 14, 46)[k]; a = np.stack([196 + t, 192 + t, 182 + t], -1); a[(o[1] - o[0]) < 3.2] = (150, 146, 138); return Image.fromarray(np.uint8(a))
def curtain():                                          # 짙은 유리 커튼월: 검은 창살
    im = noise(256, (54, 74, 84), 3, 4, 2); d = ImageDraw.Draw(im); a = np.asarray(im, float); a *= np.linspace(1.35, .8, 256)[:, None, None]; im = Image.fromarray(np.uint8(np.clip(a, 0, 255))); d = ImageDraw.Draw(im)
    for x in range(0, 256, 64): d.rectangle((x, 0, x + 5, 256), fill=(30, 33, 36))
    for y in (0, 64, 150, 210): d.rectangle((0, y, 256, y + 4), fill=(34, 38, 41))
    return im
def solar():
    im = Image.new('RGB', (128, 128), (36, 48, 78)); d = ImageDraw.Draw(im); [d.line((k, 0, k, 128), fill=(70, 84, 116)) for k in range(0, 128, 16)]; [d.line((0, k, 128, k), fill=(70, 84, 116)) for k in range(0, 128, 16)]; [d.rectangle(q, fill=(186, 192, 200)) for q in ((0, 0, 3, 128), (64, 0, 66, 128), (0, 0, 128, 3))]; return im
def board():                                            # 거푸집 무늬 콘크리트(세로 골)
    im = noise(256, (216, 208, 192), 5, 13); d = ImageDraw.Draw(im); [d.line((k, 0, k, 256), fill=(196, 187, 170)) for k in range(0, 256, 16)]; return im
def winband(): 
    im = noise(256, (222, 212, 192), 4, 15); d = ImageDraw.Draw(im); d.rectangle((0, 84, 256, 196), fill=(62, 78, 88)); [d.rectangle((k, 84, k + 5, 196), fill=(214, 208, 194)) for k in range(0, 256, 43)]; d.line((0, 250, 256, 250), fill=(170, 160, 140), width=3); return im
def mesh_f():                                           # 테니스장 짙은 그물
    im = Image.new('RGBA', (64, 64), (26, 34, 52, 190)); d = ImageDraw.Draw(im); [d.line((k, 0, k, 64), fill=(18, 24, 36, 235)) for k in range(0, 64, 8)]; [d.line((0, k, 64, k), fill=(18, 24, 36, 235)) for k in range(0, 64, 8)]; return im
MJ = '/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
def letters(s, w, h, fg, size, font=FONT):              # 바탕이 투명한 글자
    im = Image.new('RGBA', (w, h), fg + (0,)); ImageDraw.Draw(im).text((w / 2, h / 2), s, font=ImageFont.truetype(font, size, index=1), fill=fg + (255,), anchor='mm'); return im
def poster(t, sub, bg, fg, deco, w=640, h=360, seed=1): # 공연 안내판: 글자와 단순한 무늬만(실제 포스터 그림은 쓰지 않는다)
    im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im); r = random.Random(seed)
    for i in range(5): R = h * (.9 - i * .16); d.ellipse((w * .8 - R / 2, h * .5 - R / 2, w * .8 + R / 2, h * .5 + R / 2), outline=deco, width=max(4, int(h * .02)))
    f = ImageFont.truetype(MJ, int(min(h * .26, w * .1)), index=1); d.text((w * .07, h * .42), t, font=f, fill=fg, anchor='lm'); d.text((w * .07, h * .7), sub, font=ImageFont.truetype(FONT, int(min(h * .1, w * .05)), index=1), fill=fg, anchor='lm'); d.rectangle((0, 0, w - 1, h - 1), outline=(150, 152, 155), width=7); return im
def tower(bg, fg, deco, t, sub):                        # 세로 현수막 탑
    w, h = 320, 860; im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im); 
    for i in range(9): y = h * .84 + i * 14; d.arc((-80 - i * 10, y - 120, w + 80 + i * 10, y + 200), 190, 350, fill=deco, width=7)
    f = ImageFont.truetype(MJ, 118, index=1); [d.text((w / 2, 110 + i * 126), c, font=f, fill=fg, anchor='mm') for i, c in enumerate(t)]; d.text((w / 2, h - 36), sub, font=ImageFont.truetype(FONT, 26, index=1), fill=fg, anchor='mm'); return im
# ── 사진을 보고 다시 그린 무늬(큰 그림) ──
FD = __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), 'fonts/')
def stain(im, seed, amt=14, bl=(5, 38)):                # 콘크리트 물때: 세로로 길게 번진 얼룩
    a = np.asarray(im, float); h, w = a.shape[:2]; r = np.random.RandomState(seed); z = Image.fromarray(np.uint8(r.rand(h // bl[1] + 2, w // bl[0]) * 255)).resize((w, h), 3); z = np.asarray(z, float) / 255 - .5; y = Image.fromarray(np.uint8(r.rand(5, 5) * 255)).resize((w, h), 3); y = np.asarray(y, float) / 255 - .5; return Image.fromarray(np.uint8(np.clip(a + (z * amt + y * amt * .8)[..., None], 0, 255)))
def rib(c=(214, 207, 193), n=20, sz=512, seed=31, gap=44):      # 처마·난간벽의 잔골 콘크리트
    im = noise(sz, c, 6, seed); a = np.asarray(im, float); x = np.arange(sz) / (sz / n) % 1; k = np.where(x < .16, -gap, np.where(x < .28, -gap * .35, np.where(x < .42, 14, np.where(x > .9, -gap * .3, 0)))); r = np.random.RandomState(seed); j = np.repeat(r.randint(-9, 9, n), sz // n + 1)[:sz]; a += (k + j)[None, :, None]; return stain(Image.fromarray(np.uint8(np.clip(a, 0, 255))), seed)
def colc(c=(214, 208, 196)):                            # 기둥: 높이 2.7m마다 이음매, 옅은 세로 결
    im = stain(noise(512, c, 6, 33), 33, 20, (9, 90)); d = ImageDraw.Draw(im); [(d.rectangle((0, y, 512, y + 3), fill=(146, 138, 126)), d.line((0, y + 4, 512, y + 4), fill=(232, 226, 214))) for y in (0, 256)]; return im
def towerc():                                           # 무대탑: 길이가 제각각인 세로 널 자국
    im = stain(noise(512, (182, 179, 172), 6, 35), 35, 20); d = ImageDraw.Draw(im); r = random.Random(3)
    for i in range(0, 512, 32):
        d.rectangle((i, 0, i + 2, 512), fill=(142, 138, 131)); d.line((i + 3, 0, i + 3, 512), fill=(202, 199, 191)); y = r.randint(0, 90)
        while y < 512: d.rectangle((i, y, i + 31, y + 2), fill=(146, 142, 134)); y += r.randint(90, 170)
    return im
def redbr():                                            # 붉은 타일 벽
    im = Image.new('RGB', (512, 512), (112, 62, 56)); d = ImageDraw.Draw(im); r = random.Random(6)
    for j in range(0, 512, 16):
        for i in range(-64, 512, 64): t = r.randint(-16, 14); o = (j // 16 % 2) * 32; d.rectangle((i + o + 1, j + 1, i + o + 62, j + 14), fill=(160 + t, 70 + t // 2, 62 + t // 2))
    return im
def granp():                                            # 1층 돌기둥: 화강석 판
    im = noise(512, (202, 188, 170), 12, 41); d = ImageDraw.Draw(im); [d.rectangle((0, y, 512, y + 3), fill=(104, 92, 80)) for y in (0, 170, 341)]; [d.rectangle((x, 0, x + 2, 512), fill=(110, 97, 85)) for x in (0, 256)]; return im
def metalp():                                           # 은색 금속판(1.35m 칸)
    im = noise(512, (214, 221, 229), 2, 42); d = ImageDraw.Draw(im); [d.rectangle((x, 0, x + 2, 512), fill=(138, 146, 156)) for x in (0, 256)]; [d.rectangle((0, y, 512, y + 2), fill=(146, 154, 164)) for y in (0, 256)]; return im
def gblock():                                           # 유리블록
    im = Image.new('RGB', (512, 512), (150, 166, 172)); d = ImageDraw.Draw(im); r = random.Random(8)
    for j in range(0, 512, 64):
        for i in range(0, 512, 64): t = r.randint(-14, 14); d.rounded_rectangle((i + 4, j + 4, i + 59, j + 59), 7, fill=(112 + t, 134 + t, 146 + t)); d.rounded_rectangle((i + 12, j + 12, i + 51, j + 51), 6, fill=(140 + t, 162 + t, 172 + t)); d.polygon([(i + 14, j + 46), (i + 46, j + 14), (i + 50, j + 14), (i + 50, j + 50), (i + 14, j + 50)], fill=(122 + t, 144 + t, 156 + t))
    return im
def lattice():                                          # 누런 마름모 격자
    im = Image.new('RGB', (512, 512), (196, 178, 132)); d = ImageDraw.Draw(im)
    for k in range(-512, 1024, 64): d.line((k, 0, k + 512, 512), fill=(150, 130, 88), width=7); d.line((k, 512, k + 512, 0), fill=(150, 130, 88), width=7); d.line((k + 5, 0, k + 517, 512), fill=(222, 206, 164), width=3)
    return im
def seam():                                             # 거멀접기 금속 지붕
    im = noise(512, (196, 205, 216), 3, 44); d = ImageDraw.Draw(im); [(d.rectangle((x, 0, x + 6, 512), fill=(124, 133, 145)), d.rectangle((x + 7, 0, x + 10, 512), fill=(190, 199, 210))) for x in range(0, 512, 128)]; return im
def cream():                                            # 박물관 처마의 크림색 줄눈 벽
    im = stain(noise(512, (226, 218, 184), 4, 45), 45, 12); d = ImageDraw.Draw(im); [d.line((0, y, 512, y), fill=(206, 197, 162), width=2) for y in range(0, 512, 64)]; d.rectangle((0, 0, 3, 512), fill=(186, 176, 142)); return im
def woodw():                                            # 로비 안쪽 나무 벽
    im = noise(512, (176, 124, 76), 7, 46); d = ImageDraw.Draw(im); [d.rectangle((x, 0, x + 2, 512), fill=(118, 78, 46)) for x in range(0, 512, 32)]; return stain(im, 46, 22)
def lobby():                                            # 유리 안쪽: 조명 켠 로비
    im = noise(512, (92, 96, 98), 5, 47); d = ImageDraw.Draw(im); [d.rectangle((0, y, 512, y + 9), fill=(236, 230, 210)) for y in (60, 316)]; [d.rectangle((0, y + 10, 512, y + 30), fill=(58, 60, 62)) for y in (60, 316)]; [d.rectangle((x, 0, x + 26, 512), fill=(122, 116, 106)) for x in (90, 346)]; return im.filter(ImageFilter.GaussianBlur(1.2))
def mural():                                            # 잘게 붙인 타일 벽(밑그림 없이 색만)
    r = np.random.RandomState(9); H, W = 40, 120; y = np.linspace(0, 1, H)[:, None]; a = np.stack([np.broadcast_to(b0 + (b1 - b0) * y, (H, W)) for b0, b1 in ((120, 112), (182, 104), (196, 168))], -1) + r.randn(H, W, 1) * 16; im = Image.fromarray(np.uint8(np.clip(a, 0, 255))).resize((960, 320), 0); d = ImageDraw.Draw(im); [d.line((x, 0, x, 320), fill=(92, 110, 120)) for x in range(0, 960, 8)]; [d.line((0, y_, 960, y_), fill=(92, 110, 120)) for y_ in range(0, 320, 8)]; return im
SA = {}                                                 # 글자 그림의 가로/세로 비
def word(k, s, fg, font, px=240, sq=1., sp=0, sub=None, subf=None):      # 글자만 꽉 차게 자른 투명 그림
    def f():
        F = ImageFont.truetype(FD + font, px); xs = [0]; [xs.append(xs[-1] + F.getlength(c) + sp) for c in s]; im = Image.new('L', (int(xs[-1]) + px, px * 2), 0); d = ImageDraw.Draw(im); [d.text((x + px // 4, px // 3), c, font=F, fill=255) for x, c in zip(xs, s)]; im = im.crop(im.getbbox())
        if sub: F2 = ImageFont.truetype(FD + subf, int(px * .62)); i2 = Image.new('L', (int(F2.getlength(sub)) + 40, px), 0); ImageDraw.Draw(i2).text((10, 10), sub, font=F2, fill=255); i2 = i2.crop(i2.getbbox()); w = im.width + px // 5 + i2.width; q = Image.new('L', (w, im.height), 0); q.paste(im, (0, 0)); q.paste(i2, (im.width + px // 5, im.height - i2.height - int(px * .06))); im = q
        if sq != 1: im = im.resize((int(im.width * sq), im.height), 3)
        p = 8; o = Image.new('L', (im.width + 2 * p, im.height + 2 * p), 0); o.paste(im, (p, p)); r = Image.new('RGBA', o.size, fg + (0,)); r.putalpha(o); return r
    SA[k] = (lambda q: q.width / q.height)(f()); return (f, 0, '#ffffff', .6, 0, 1, 'MASK')
def logo(): return Image.new('RGBA', (512, 384), (255, 255, 255, 0))      # 로고 자리: 비워 둔다. 간판 편집기에서 그림을 넣는다
SA['s_logo'] = 512 / 384
def infopost():                                         # 계단길 들머리의 검은 보행 안내판
    im = Image.new('RGB', (512, 1290), (38, 36, 35)); d = ImageDraw.Draw(im); F = lambda n: ImageFont.truetype(FD + 'nanum-gothic.ttf', n); W = (226, 222, 214); d.text((256, 110), '국립극장 방문', font=F(54), fill=W, anchor='mm'); d.text((256, 176), '보행자 안내', font=F(54), fill=W, anchor='mm'); d.line((60, 226, 452, 226), fill=W, width=3); d.text((110, 300), '공연장 가는 길', font=F(44), fill=W, anchor='lm')
    for i, t in enumerate(('해오름극장', '달오름극장', '하늘극장', '별오름극장', '공연예술박물관')): d.text((140, 384 + i * 70), t, font=F(42), fill=W, anchor='lm'); d.rectangle((116, 366 + i * 70, 120, 402 + i * 70), fill=W)
    d.line((120, 850, 380, 850), fill=(206, 150, 74), width=8); d.line((310, 780, 380, 850, 310, 920), fill=(206, 150, 74), width=8); d.text((256, 1010), '200m', font=F(64), fill=W, anchor='mm'); return im
def guide():                                            # 남색 안내판
    im = Image.new('RGB', (900, 560), (74, 78, 100)); d = ImageDraw.Draw(im); F = ImageFont.truetype(FD + 'sunflower.ttf', 62)
    for i, (t, x, y) in enumerate((('해오름극장', 150, 120), ('달오름극장', 150, 270), ('하늘극장', 150, 420), ('별오름극장', 580, 120), ('공연예술박물관', 560, 270))): d.text((x, y), t, font=F if len(t) < 7 else ImageFont.truetype(FD + 'sunflower.ttf', 46), fill=(236, 236, 240), anchor='lm'); q = x - 50; d.line((q, y + 34, q, y - 34, q - 22, y - 10), fill=(236, 236, 240), width=7); d.line((q, y - 34, q + 22, y - 10), fill=(236, 236, 240), width=7)
    return im
def skyband():
    im = Image.new('RGB', (1800, 200), (22, 21, 22)); d = ImageDraw.Draw(im); d.text((70, 104), '하늘극장', font=ImageFont.truetype(FD + 'gothic-a1.ttf', 142), fill=(206, 200, 192), anchor='lm', stroke_width=2, stroke_fill=(206, 200, 192)); d.text((700, 122), 'Haneul Round Theater', font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc', 92), fill=(176, 170, 160), anchor='lm'); return im
WARM = (232, 230, 224)
def banner():                                           # 박물관 기둥 사이 세로 현수막
    im = Image.new('RGB', (176, 1050), (34, 112, 196)); d = ImageDraw.Draw(im); [d.line((0, y, 176, y - 90), fill=(66, 148, 224), width=10) for y in range(640, 1180, 36)]; F = ImageFont.truetype(FD + 'nanum-gothic.ttf', 84); [d.text((88, 90 + i * 98), c, font=F, fill=(244, 248, 252), anchor='mm') for i, c in enumerate('공연예술')]; return im
W_ = (232, 226, 214)
MAT = {  # 이름: (그림, 그림 한 장이 덮는 m, 색, 거칠기, 금속, 양면, 빛남)
    'plz': (lambda: tiles(512, 64, 64, [W_, (224, 217, 203), (238, 233, 223)], [6, 3, 2], 2, (206, 199, 186)), 9.6, '#ffffff', .85, 0, 0), 'gran': (lambda: noise(128, (203, 199, 190), 6, 5), 3, '#ffffff', .85, 0, 1), 'conc': (conc, 8, '#ffffff', .85, 0, 1),
    'asph': (lambda: noise(128, (92, 92, 94), 5, 9), 5, '#ffffff', .95, 0, 0), 'brickr': (lambda: bricks((158, 104, 84), (120, 86, 74), 2), 3.2, '#ffffff', .95, 0, 0), 'brick': (lambda: bricks((178, 112, 74), (150, 130, 112), 5), 2.2, '#ffffff', .95, 0, 1), 'redp': (lambda: noise(128, (168, 88, 70), 6, 6), 4, '#ffffff', .95, 0, 0), 'stonep': (flag, 6, '#ffffff', .9, 0, 0),
    'turf': (lambda: noise(128, (70, 130, 62), 7, 11), 3, '#ffffff', 1, 0, 0), 'wood': (lambda: tiles(128, 128, 16, [(150, 118, 84), (138, 108, 78)], [1, 1], 4, (96, 74, 54)), 3, '#ffffff', .9, 0, 0), 'court': (lambda: noise(128, (70, 128, 184), 3, 12), 4, '#ffffff', .9, 0, 0), 'grass': (lambda: noise(256, (104, 126, 64), 11, 6, 1), 9, '#ffffff', 1, 0, 0), 'dry': (lambda: noise(256, (134, 126, 74), 13, 16, 1), 9, '#ffffff', 1, 0, 0), 'floor': (lambda: noise(256, (50, 62, 36), 10, 8, 1), 10, '#ffffff', 1, 0, 0),
    'gwall': (lambda: blocks(64, 32, (190, 180, 162), (128, 120, 106), 4, 9), 6.4, '#ffffff', .95, 0, 1), 'rock': (stone, 5, '#ffffff', .95, 0, 1), 'curt': (curtain, 6, '#ffffff', .22, .25, 1), 'board': (board, 5, '#ffffff', .9, 0, 1), 'solar': (solar, 2.6, '#ffffff', .3, .2, 1), 'band': (winband, 4.3, '#ffffff', .8, 0, 1), 'mesh': (mesh_f, 1.2, '#ffffff', .9, 0, 1, 'BLEND'),
    'rib': (rib, 2.4, '#ffffff', .95, 0, 1), 'colc': (colc, 5.4, '#ffffff', .92, 0, 1), 'towerc': (towerc, 8, '#ffffff', .95, 0, 1), 'redbr': (redbr, 2.4, '#ffffff', .85, 0, 1), 'granp': (granp, 2.7, '#ffffff', .8, 0, 1), 'metalp': (metalp, 2.7, '#ffffff', .38, .3, 1), 'gblock': (gblock, 1.6, '#ffffff', .3, .1, 1), 'lattice': (lattice, 1.8, '#ffffff', .9, 0, 1), 'seam': (seam, 2.4, '#ffffff', .42, .35, 1), 'cream': (cream, 2.6, '#ffffff', .9, 0, 1), 'woodw': (woodw, 3, '#ffffff', .8, 0, 1), 'lobby': (lobby, 9.4, '#ffffff', .8, 0, 1),
    'glasst': (None, 1, '#74aecb', .06, .3, 1, .46), 'glassg': (None, 1, '#8fc0bd', .08, .1, 1, .5), 'glassd': (None, 1, '#39484f', .1, .2, 1, .62),
    'paint': (None, 1, '#ffffff', .75, 0, 1), 'metal': (None, 1, '#aeb6c0', .45, .35, 1), 'glassc': (None, 1, '#a9d6cf', .1, .1, 1, .36), 'leaf': (None, 1, '#ffffff', 1, 0, 0), 'steel': (None, 1, '#c9ccce', .35, .6, 1)}
SIGN = {
    's_roof': word('s_roof', '국립극장', WARM, 'ibm-plex-sans-kr.ttf', 300, 1, 16), 's_wall': word('s_wall', '국립극장', (250, 250, 248), 'ibm-plex-sans-kr.ttf', 300, 1, 30), 's_hae': word('s_hae', '해오름극장', (240, 242, 244), 'sunflower.ttf', 200), 's_yun': word('s_yun', '센트럴 윤잇', (240, 242, 244), 'nanum-gothic.ttf', 160), 's_dal': word('s_dal', '달오름극장', (244, 243, 238), 'sunflower.ttf', 220), 's_mus': word('s_mus', '공연예술박물관', (150, 148, 142), 'nanum-gothic.ttf', 220, .86), 's_byeol': word('s_byeol', '별오름극장', (128, 116, 92), 'sunflower.ttf', 200), 's_hae2': word('s_hae2', '해오름극장', (226, 220, 208), 'sunflower.ttf', 160),
    's_b4': (banner, 0, '#ffffff', .8, 0, 1), 's_logo': (logo, 0, '#ffffff', .6, 0, 1, 'MASK'), 's_sky': (skyband, 0, '#ffffff', .6, 0, 1), 's_info': (infopost, 0, '#ffffff', .6, 0, 1), 's_guide': (guide, 0, '#ffffff', .6, 0, 1), 's_mural': (mural, 0, '#ffffff', .7, 0, 1), 's_b1': (lambda: poster('정오의 음악회', '국립극장 레퍼토리시즌', (196, 206, 222), (38, 40, 58), (150, 166, 196), 480, 640, 6), 0, '#ffffff', .8, 0, 1), 's_b2': (lambda: poster('국립극장', '레퍼토리시즌', (232, 226, 234), (110, 40, 84), (196, 150, 180), 400, 720, 7), 0, '#ffffff', .8, 0, 1), 's_b3': (lambda: poster('문화광장', '국립극장 야외 공연', (74, 158, 196), (26, 34, 44), (246, 206, 84), 860, 640, 8), 0, '#ffffff', .8, 0, 1),
    's_ten': (lambda: text('장충테니스장', 640, 150, (38, 74, 128), (250, 250, 246), 92), 0, '#ffffff', .7, 0, 1), 's_mon': (lambda: text('3·1독립운동기념탑', 1100, 150, (150, 152, 150), (34, 34, 32), 104), 0, '#ffffff', .8, 0, 1),
    's_t1': (lambda: tower((240, 232, 212), (48, 44, 70), (196, 96, 70), '국립극장', '해오름 · 달오름 · 하늘'), 0, '#ffffff', .8, 0, 1), 's_t2': (lambda: tower((52, 46, 92), (244, 238, 222), (226, 178, 84), '국립창극단', '레퍼토리시즌'), 0, '#ffffff', .8, 0, 1), 's_t3': (lambda: tower((44, 44, 48), (240, 238, 232), (150, 160, 176), '국립무용단', '레퍼토리시즌'), 0, '#ffffff', .8, 0, 1),
    's_p1': (lambda: poster('국립창극단', '국립극장 레퍼토리시즌', (184, 42, 50), (252, 246, 236), (226, 120, 104)), 0, '#ffffff', .6, 0, 1), 's_p2': (lambda: poster('국립무용단', '국립극장 레퍼토리시즌', (214, 72, 150), (255, 250, 252), (250, 176, 214), seed=2), 0, '#ffffff', .6, 0, 1), 's_p3': (lambda: poster('국립국악관현악단', '국립극장 레퍼토리시즌', (126, 168, 62), (250, 252, 240), (186, 212, 132), seed=3), 0, '#ffffff', .6, 0, 1), 's_p4': (lambda: poster('국립극장', '해오름 · 달오름 · 하늘', (244, 243, 240), (34, 34, 38), (200, 196, 188), seed=4), 0, '#ffffff', .6, 0, 1), 's_p5': (lambda: poster('완창판소리', '국립극장 하늘', (122, 174, 204), (26, 38, 62), (196, 224, 238), seed=5), 0, '#ffffff', .6, 0, 1)}
MAT.update(SIGN)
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
            if t[0]: im.append(dict(bufferView=view(png(t[0]())), mimeType='image/png')); tx.append(dict(source=len(im) - 1, sampler=0)); q['pbrMetallicRoughness']['baseColorTexture'] = dict(index=len(tx) - 1)
            if m.startswith('s_') and t[0]: q.update(emissiveTexture=dict(index=len(tx) - 1), emissiveFactor=[.38] * 3)
            ms.append(q); at = dict(POSITION=acc(P[ix].astype('<f4'), 'VEC3', 5126, True), NORMAL=acc(N[ix].astype('<f4'), 'VEC3', 5126)); 
            if t[0]: at['TEXCOORD_0'] = acc(U[ix].astype('<f4'), 'VEC2', 5126)
            if np.ptp(C, axis=0).max() > 0 or C.min() < .999: at['COLOR_0'] = acc(C[ix].astype('<f4'), 'VEC3', 5126)
            pr.append(dict(name=m, primitives=[dict(attributes=at, indices=acc(inv.ravel().astype('<u4'), 'SCALAR', 5125), material=len(ms) - 1)]))
        J = dict(asset=dict(version='2.0', generator='make_theater'), scene=0, scenes=[dict(nodes=list(range(len(pr))))], nodes=[dict(mesh=i, name=p['name']) for i, p in enumerate(pr)], meshes=pr, materials=ms, textures=tx, images=im, samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)], bufferViews=bv, accessors=ac, buffers=[dict(byteLength=len(B))]); [J.pop(k) for k in ('textures', 'images') if not J[k]]
        j = json.dumps(J, separators=(',', ':'), ensure_ascii=False).encode(); j += b' ' * (-len(j) % 4)
        while len(B) % 4: B.append(0)
        open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(B)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(B), 0x004E4942) + bytes(B)); print(path, '삼각형', n, round((len(j) + len(B)) / 1e6, 2), 'MB')

# 박물관 무늬. 국립극장 도구(mesh.py)의 GLB 쓰기와 기본 무늬를 그대로 쓰고 여기서 더한다
import os, sys, random, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_theater'))
import mesh as _m
from mesh import Mesh, MAT, SA, noise, stain, word, logo, hexc, lin, FD
_m.FD = ''; NOTO = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'      # 모든 한글이 들어 있는 글꼴
N5 = 512
def grain(im, a=3, s=1): x = np.asarray(im, float); return Image.fromarray(np.uint8(np.clip(x + np.random.RandomState(s).randn(*x.shape[:2], 1) * a, 0, 255)))
def plz2():                                             # 열린마당: 긴 돌판을 엇갈려 깔고 짙은 판이 섞인다
    im = Image.new('RGB', (1024, 1024), (150, 147, 141)); d = ImageDraw.Draw(im); r = random.Random(3); C = [(152, 149, 143), (160, 155, 146), (143, 141, 137), (122, 122, 121), (170, 164, 152)]
    for j in range(0, 1024, 64):
        x = -r.randint(0, 120)
        while x < 1024: w = r.choice((96, 128, 192)); c = r.choices(C, (5, 4, 4, 3, 2))[0]; t = r.randint(-4, 4); d.rectangle((x, j, x + w - 2, j + 62), fill=tuple(v + t for v in c)); x += w
    return grain(im.filter(ImageFilter.GaussianBlur(.5)), 4, 5)
def gslab(c=(190, 185, 175), w=128, h=64, j=(160, 155, 146), seed=6, n=5):
    im = Image.new('RGB', (N5, N5), j); d = ImageDraw.Draw(im); r = random.Random(seed)
    for y in range(0, N5, h):
        o = (y // h % 2) * w // 2
        for x in range(-w, N5 + w, w): t = random.Random((y * 7 + (x % N5) * 3 + seed)).randint(-9, 8); d.rectangle((x + o + 1, y + 1, x + o + w - 1, y + h - 1), fill=tuple(v + t for v in c))
    return grain(im, n, seed)
def wallst(rough):                                      # 큰 벽 돌판: .75m 줄눈, 세로로 짙은 조각이 섞인다. 아래쪽은 더 거칠게
    im = Image.new('RGB', (1024, 1024), (218, 216, 209)); d = ImageDraw.Draw(im); r = random.Random(11 + rough)
    for j in range(0, 1024, 64):
        x = 0
        while x < 1024:
            w = r.choice((64, 96, 128, 128)); w = min(w, 1024 - x); t = r.randint(-5, 5) - (r.choice((0, 0, 9, 17, 24)) if rough else r.choice((0, 0, 0, 5))); d.rectangle((x, j, x + w, j + 64), fill=(220 + t, 218 + t, 211 + t)); d.line((x, j, x, j + 64), fill=(198 + t, 196 + t, 189 + t), width=2); x += w
        d.line((0, j, 1024, j), fill=(194, 192, 184), width=3); d.line((0, j + 3, 1024, j + 3), fill=(228, 226, 219))
    return grain(stain(im, 5 + rough, 9, (9, 200)), 4, 2)
def tglass(base=(98, 158, 156), nx=4, ny=8, seed=4, dark=(18, 40, 42), fr=(96, 138, 136), dk=.08):      # 청록 유리벽
    im = Image.new('RGB', (1024, 1024), base); d = ImageDraw.Draw(im); r = random.Random(seed); w, h = 1024 // nx, 1024 // ny
    for j in range(ny):
        row = (j % 4 == 3)
        for i in range(nx):
            t = r.randint(-9, 12); c = tuple(int(b * .62) + t for b in base) if row else tuple(b + t for b in base); x, y = i * w, j * h; d.rectangle((x, y, x + w, y + h), fill=c)
            if not row: d.polygon([(x, y + h), (x + w * .5, y), (x + w * .8, y), (x + w * .3, y + h)], fill=tuple(min(255, v + 10) for v in c))
            if not row and r.random() < dk: d.rectangle((x + 14, y + 18, x + w - 14, y + h - 14), fill=tuple(int(v * .6) for v in c))
    for i in range(nx + 1): d.rectangle((i * w - 4, 0, i * w + 4, 1024), fill=fr)
    for j in range(ny + 1): d.rectangle((0, j * h - 3, 1024, j * h + 3), fill=fr)
    a = np.asarray(im, float); a *= np.linspace(1.1, .92, 1024)[:, None, None]; return Image.fromarray(np.uint8(np.clip(a, 0, 255)))
def grille():                                           # 열린마당 천장: 어두운 루버 격자
    im = Image.new('RGB', (N5, N5), (62, 62, 63)); d = ImageDraw.Draw(im)
    for k in range(0, N5, 32): d.rectangle((0, k, N5, k + 9), fill=(146, 145, 142)); d.rectangle((0, k + 10, N5, k + 13), fill=(54, 55, 56))
    for k in range(0, N5, 64): d.rectangle((k, 0, k + 5, N5), fill=(108, 108, 107))
    return im
def roofc(c=(132, 123, 110)): return stain(noise(N5, c, 7, 21), 22, 34, (40, 50))
def zinc():
    im = noise(N5, (86, 91, 95), 3, 23); d = ImageDraw.Draw(im); [(d.rectangle((0, k, N5, k + 3), fill=(62, 66, 70)), d.line((0, k + 4, N5, k + 4), fill=(112, 117, 121))) for k in range(0, N5, 32)]; return im
def skyg():
    im = Image.new('RGB', (N5, N5), (150, 196, 206)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 300, N5), fill=(206, 226, 232)); d.rectangle((430, 0, N5, N5), fill=(104, 140, 152)); [d.line((0, k, N5, k), fill=(226, 234, 236), width=4) for k in range(0, N5, 64)]; d.rectangle((0, 0, 9, N5), fill=(236, 238, 238)); return im
def hanst():                                            # 한글박물관 돌판: 세로로 긴 판
    im = Image.new('RGB', (N5, N5), (180, 177, 168)); d = ImageDraw.Draw(im); r = random.Random(8)
    for j in range(0, N5, 128):
        for i in range(-64, N5, 64): t = r.randint(-8, 7); o = (j // 128 % 2) * 32; d.rectangle((i + o, j, i + o + 62, j + 126), fill=(204 + t, 202 + t, 194 + t)); d.line((i + o, j, i + o, j + 128), fill=(172, 170, 162), width=2)
        d.line((0, j, N5, j), fill=(146, 143, 135), width=3)
    return grain(stain(im, 9, 10), 4, 8)
def louv(c=(122, 124, 124)):
    im = Image.new('RGB', (256, 256), c); d = ImageDraw.Draw(im); [(d.rectangle((0, k, 256, k + 5), fill=tuple(int(v * .55) for v in c)), d.rectangle((0, k + 6, 256, k + 9), fill=tuple(min(255, int(v * 1.25)) for v in c))) for k in range(0, 256, 22)]; return im
def giwa(c):                                            # 기와골(세로)과 가로 겹침
    im = Image.new('RGB', (256, 256), c); d = ImageDraw.Draw(im); f = lambda k: tuple(int(np.clip(v * k, 0, 255)) for v in c)
    for x in range(0, 256, 32): d.rectangle((x, 0, x + 13, 256), fill=f(.6)); d.rectangle((x + 14, 0, x + 17, 256), fill=f(.85)); d.rectangle((x + 21, 0, x + 25, 256), fill=f(1.28))
    for y in range(0, 256, 32): d.line((0, y, 256, y), fill=f(.66), width=3)
    return im
def latt():                                             # 돌격자 잔디 마당
    im = noise(N5, (104, 122, 78), 12, 26, 1); d = ImageDraw.Draw(im)
    for k in range(0, N5, 64): d.rectangle((k, 0, k + 17, N5), fill=(188, 183, 172)); d.rectangle((0, k, N5, k + 17), fill=(188, 183, 172))
    return grain(im, 3)
def cobble():
    im = Image.new('RGB', (256, 256), (150, 146, 138)); d = ImageDraw.Draw(im); r = random.Random(5)
    for j in range(0, 256, 16):
        for i in range(0, 256, 16): t = r.randint(-16, 12); d.rounded_rectangle((i + 1, j + 1, i + 14, j + 14), 3, fill=(184 + t, 180 + t, 170 + t))
    return im
def dancheong():                                        # 처마 밑: 초록 바탕에 붉은·흰 띠(간단한 무늬)
    im = Image.new('RGB', (256, 128), (38, 120, 92)); d = ImageDraw.Draw(im)
    for x in range(0, 256, 32): d.rectangle((x, 20, x + 14, 108), fill=(24, 84, 66)); d.ellipse((x + 2, 52, x + 13, 63), fill=(214, 96, 62)); d.line((x + 15, 20, x + 15, 108), fill=(226, 214, 190), width=2)
    d.rectangle((0, 0, 256, 16), fill=(172, 62, 48)); d.rectangle((0, 112, 256, 128), fill=(172, 62, 48)); d.line((0, 18, 256, 18), fill=(230, 222, 200), width=3); return im
def doors():                                            # 유리문 줄
    im = Image.new('RGB', (512, 256), (30, 36, 38)); d = ImageDraw.Draw(im)
    for x in range(0, 512, 64): d.rectangle((x + 5, 12, x + 59, 256), fill=(58, 74, 78)); d.polygon([(x + 5, 256), (x + 34, 12), (x + 46, 12), (x + 17, 256)], fill=(82, 100, 104)); d.line((x + (56 if x // 64 % 2 == 0 else 8), 120, x + (56 if x // 64 % 2 == 0 else 8), 170), fill=(214, 214, 210), width=4); d.rectangle((x, 0, x + 4, 256), fill=(150, 152, 152))
    return im
def conswall():                                         # 보존과학센터: 밝은 벽과 가로 창
    im = noise(N5, (222, 219, 212), 3, 31); d = ImageDraw.Draw(im)
    for y in (70, 326):
        d.rectangle((0, y, N5, y + 120), fill=(64, 80, 88)); [d.rectangle((x, y, x + 7, y + 120), fill=(206, 204, 198)) for x in range(0, N5, 64)]; d.line((0, y + 60, N5, y + 60), fill=(120, 130, 134), width=3)
    [d.line((0, y, N5, y), fill=(190, 187, 180), width=3) for y in (0, 40, 220, 256, 296, 476)]; return im
def lite(): return Image.new('RGB', (16, 16), (255, 236, 196))
def w2(px, *a, **k): return word(*a, px=px, **k)
MAT['floor'] = (lambda: noise(256, (74, 84, 48), 10, 8, 1), 10, '#ffffff', 1, 0, 0); MAT['grass'] = (lambda: noise(256, (98, 114, 62), 9, 6, 1), 9, '#ffffff', 1, 0, 0)
DK_, WH, BR = (52, 50, 47), (246, 246, 242), (88, 80, 70)
MAT.update({
    'plz2': (plz2, 14, '#ffffff', .86, 0, 0), 'gslab': (gslab, 4.8, '#ffffff', .88, 0, 1), 'gran': (lambda: noise(256, (186, 181, 171), 7, 5), 3, '#ffffff', .85, 0, 1), 'wallst': (lambda: wallst(0), 12, '#ffffff', .82, 0, 1), 'wallsr': (lambda: wallst(1), 12, '#ffffff', .88, 0, 1),
    'tglass': (tglass, 8, '#ffffff', .18, .35, 1), 'rglass': (lambda: tglass((74, 104, 103), 4, 4, 9, fr=(90, 98, 97)), 9, '#ffffff', .15, .35, 1), 'fglass': (lambda: tglass((128, 166, 164), 4, 4, 12, fr=(84, 96, 96)), 9, '#ffffff', .25, .1, 1), 'grille': (grille, 4, '#ffffff', .9, 0, 1), 'roofc': (roofc, 14, '#ffffff', .95, 0, 1), 'zinc': (zinc, 5, '#ffffff', .5, .4, 1), 'skyg': (skyg, 0, '#ffffff', .2, .2, 1),
    'hanst': (hanst, 4.8, '#ffffff', .85, 0, 1), 'louv': (louv, 2.6, '#ffffff', .6, .2, 1), 'giwa': (lambda: giwa((88, 92, 98)), 2.4, '#ffffff', .8, 0, 1), 'chung': (lambda: giwa((112, 168, 146)), 2.4, '#ffffff', .5, .1, 1), 'dan': (dancheong, 0, '#ffffff', .8, 0, 1), 'latt': (latt, 8, '#ffffff', .95, 0, 0), 'cobble': (cobble, 2.6, '#ffffff', .92, 0, 0), 'ochre': (lambda: noise(256, (178, 126, 78), 7, 34), 5, '#ffffff', 1, 0, 0), 'soil': (lambda: noise(256, (172, 142, 122), 7, 35), 6, '#ffffff', 1, 0, 0), 'sand': (lambda: noise(256, (196, 176, 146), 8, 36), 6, '#ffffff', 1, 0, 0), 'bed': (lambda: noise(128, (78, 84, 62), 9, 37, 1), 6, '#ffffff', 1, 0, 0), 'turf2': (lambda: noise(256, (140, 134, 82), 12, 38, 1), 7, '#ffffff', 1, 0, 0), 'deckw': (lambda: gslab((176, 168, 154), 64, 64, (150, 142, 128), 9), 4.8, '#ffffff', .9, 0, 0),
    'doors': (doors, 0, '#ffffff', .3, .1, 1), 'cons': (conswall, 8.6, '#ffffff', .8, 0, 1), 's_lite': (lite, 0, '#ffffff', .5, 0, 1), 'rockc': (None, 1, '#ffffff', .95, 0, 0), 'water': (None, 1, '#4c6e66', .12, .2, 0, .78), 'glassr': (None, 1, '#9fc3c0', .08, .1, 1, .42), 'lily': (None, 1, '#ffffff', .9, 0, 0)})
SIGN = {
    's_stone': w2(260, 's_stone', '국립중앙박물관', DK_, NOTO, sp=8), 's_stone_en': w2(120, 's_stone_en', 'National Museum of Korea', DK_, NOTO), 's_hall': w2(240, 's_hall', '전시관', DK_, NOTO, sp=30), 's_hall_en': w2(120, 's_hall_en', 'Exhibition Hall', DK_, NOTO), 's_in': w2(120, 's_in', '들어가는 곳', DK_, NOTO), 's_out': w2(120, 's_out', '나오는 곳', DK_, NOTO),
    's_sp': w2(200, 's_sp', '특별전시실', DK_, NOTO, sp=14), 's_yong': w2(260, 's_yong', '극장 용', WH, NOTO, sp=10), 's_child': w2(200, 's_child', '어린이박물관', DK_, NOTO, sp=10), 's_rest': w2(200, 's_rest', '거울못식당', DK_, NOTO, sp=8), 's_cu': w2(200, 's_cu', 'CU', (96, 54, 140), NOTO), 's_ediya': w2(180, 's_ediya', '이디야커피', (30, 50, 104), NOTO),
    's_han': w2(260, 's_han', '국립한글박물관', DK_, NOTO, sp=8), 's_han_en': w2(120, 's_han_en', 'National Hangeul Museum', DK_, NOTO), 's_bell': w2(200, 's_bell', '보신각종', WH, NOTO, sp=20),
    's_logo': (logo, 0, '#ffffff', .6, 0, 1, 'MASK'), 's_hlogo': (logo, 0, '#ffffff', .6, 0, 1, 'MASK'), 's_ylogo': (logo, 0, '#ffffff', .6, 0, 1, 'MASK'), 's_banner': (lambda: Image.new('RGBA', (768, 720), (255, 255, 255, 0)), 0, '#ffffff', .8, 0, 1, 'MASK')}
MAT.update(SIGN); SA.update(s_logo=512 / 384, s_hlogo=512 / 384, s_ylogo=512 / 384)

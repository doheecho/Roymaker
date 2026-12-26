"""무늬 그림(사진을 보고 다시 그린 것). 이름 → dict(tex, t=(가로 m, 세로 m))"""
import random, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
R = random.Random(7)
def new(w, h, c): im = Image.new('RGB', (w, h), c); return im, ImageDraw.Draw(im)
def noise(im, a=9, seed=1, blur=0):
    r = np.random.default_rng(seed); n = r.normal(0, a, (im.height, im.width, 1)); x = np.asarray(im).astype(float) + n
    return Image.fromarray(x.clip(0, 255).astype('u1'))
def mix(c, d): return tuple(max(0, min(255, v + d)) for v in c)
def stones(w, h, rows, wmin, wmax, cols, joint, lw, jit=0, var=14):
    im, d = new(w, h, joint); y = 0; hs = [h / rows] * rows if isinstance(rows, int) else [r * h for r in rows]
    for rh in hs:
        ws = []
        while sum(ws) < w - wmin / 2: ws.append(R.uniform(wmin, wmax))
        k = w / sum(ws); x = -R.random() * wmax
        for ww in (v * k for v in ws):
            c = mix(R.choice(cols), R.randint(-var, var)); J = [R.uniform(0, jit) for _ in range(8)]
            for a in (x, x + w):   # 좌우가 이어지게 두 번
                q = [(a + lw + J[0], y + lw + J[1]), (a + ww - lw - J[2], y + lw + J[3]), (a + ww - lw - J[4], y + rh - lw - J[5]), (a + lw + J[6], y + rh - lw - J[7])]
                d.polygon(q, fill=c); d.line([q[0], q[1]], fill=mix(c, 16), width=2); d.line([q[3], q[2]], fill=mix(c, -18), width=2)
            x += ww
        y += rh
    return im
RED, RED2, PINK, GRN, GRN2 = (128, 46, 38), (104, 34, 30), (170, 86, 80), (70, 116, 92), (38, 58, 46)
def lattice(d, x0, y0, x1, y1, step=7, bg=(34, 44, 38), ln=(78, 104, 84)):
    d.rectangle([x0, y0, x1, y1], fill=bg)
    for x in np.arange(x0, x1, step): d.line([x, y0, x, y1], fill=ln)
    for y in np.arange(y0, y1, step): d.line([x0, y, x1, y], fill=ln)
    d.rectangle([x0, y0, x1, y1], outline=(96, 124, 98), width=4)
def beam(d, w, y0, y1):       # 단청 창방
    d.rectangle([0, y0, w, y1], fill=GRN); h = y1 - y0
    for x in (0, w):
        for k, c in enumerate([(196, 110, 84), (224, 196, 160), (60, 86, 120), (150, 56, 44)]):
            r = 46 - k * 10; d.ellipse([x - r, (y0 + y1) / 2 - h * .42 * (1 - k * .16), x + r, (y0 + y1) / 2 + h * .42 * (1 - k * .16)], fill=c)
    d.line([0, y0, w, y0], fill=(40, 70, 56), width=3); d.line([0, y1, w, y1], fill=(40, 70, 56), width=3)
def lower_wall(im, y0, y1, w):   # 화방벽: 아래 네모돌, 위 회색 벽돌
    h = y1 - y0; m = int(h * .52)
    b = stones(w, m, 9, 40, 58, [(150, 132, 116), (140, 124, 110), (158, 140, 122)], (206, 196, 180), 1.6); im.paste(b, (0, y0 + 12))
    s = stones(w, h - m - 12, 5, 44, 66, [(158, 142, 126), (146, 130, 116), (168, 152, 134)], (216, 208, 194), 3, 1.5); im.paste(s, (0, y0 + 12 + m))
    ImageDraw.Draw(im).rectangle([0, y0, w, y0 + 14], fill=(196, 184, 164))
def bay(kind):                 # 행각 한 칸 512×448 = 3.9 × 3.4m
    w, h = 512, 448; im, d = new(w, h, PINK); beam(d, w, 0, 44); d.rectangle([0, 44, w, 58], fill=RED)
    if kind in ('lat', 'oct'):
        y1 = 214; d.rectangle([0, 58, w, y1], fill=(158, 74, 68)); d.rectangle([0, y1 - 16, w, y1 + 6], fill=RED)
        if kind == 'lat':
            lattice(d, 128, 68, w - 128, y1 - 22)
            for a in (30, w - 118): d.rectangle([a, 68, a + 88, y1 - 22], fill=(172, 84, 76), outline=RED2, width=4)
        else:
            c = 26; x0, x1, a, b = 110, w - 110, 82, y1 - 34; P = [(x0 + c, a), (x1 - c, a), (x1, a + c), (x1, b - c), (x1 - c, b), (x0 + c, b), (x0, b - c), (x0, a + c)]; d.polygon(P, fill=(40, 52, 44))
            m = Image.new('L', im.size, 0); ImageDraw.Draw(m).polygon(P, fill=255); l, e = new(w, h, (36, 48, 40)); [e.line([x, 0, x, h], fill=(84, 110, 88)) for x in range(0, w, 9)]; [e.line([0, y, w, y], fill=(84, 110, 88)) for y in range(0, h, 9)]; im.paste(l, (0, 0), m); d.line(P + [P[0]], fill=(74, 100, 78), width=8)
        lower_wall(im, y1 + 6, h, w)
    elif kind == 'latw':       # 사정문 행각: 넓은 살창
        y1 = 190; d.rectangle([0, 58, w, y1], fill=RED); lattice(d, 44, 66, w / 2 - 3, y1 - 14); lattice(d, w / 2 + 3, 66, w - 44, y1 - 14); d.rectangle([0, y1 - 8, w, y1 + 8], fill=(150, 58, 46)); lower_wall(im, y1 + 8, h, w)
    elif kind == 'in':         # 안쪽 판벽 + 작은 살창
        d.rectangle([0, 58, w, h], fill=(122, 48, 42)); lattice(d, 190, 84, w - 190, 160, 8)
        for a in (24, 190, w - 178): d.rectangle([a, 190, a + 154, h - 24], outline=RED2, width=5)
        for a in (24, w - 178): d.rectangle([a, 78, a + 154, 176], outline=RED2, width=5)
        d.rectangle([0, 176, w, 190], fill=RED2); d.rectangle([0, h - 22, w, h], fill=(150, 140, 126))
    for x in (0, w - 16): d.rectangle([x, 44, x + 16, h], fill=RED)
    return noise(im, 6)
def ddi(kind):                  # 방 행각 한 칸: 띠살창(흠경각·경성전 서쪽 거리뷰). ddi 두 짝, ddi4 네 짝, pan 판벽, jjok 쪽문
    w, h = 512, 448; im, d = new(w, h, (124, 44, 38)); beam(d, w, 0, 44); PK = (166, 88, 84)
    def door(x0, x1, y0=112, y1=338):
        d.rectangle([x0, y0, x1, y1], fill=(150, 148, 122)); d.rectangle([x0 + 9, y0 + 10, x1 - 9, y1 - 44], fill=(206, 200, 178)); d.rectangle([x0 + 9, y1 - 36, x1 - 9, y1 - 8], fill=(138, 136, 112))
        for x in np.arange(x0 + 15, x1 - 9, 8): d.line([x, y0 + 10, x, y1 - 44], fill=(140, 140, 114), width=3)
        for a in ((y0 + 14, 5), ((y0 + y1) // 2 - 36, 7), (y1 - 74, 5)):
            for j in range(a[1]): d.line([x0 + 9, a[0] + j * 6, x1 - 9, a[0] + j * 6], fill=(134, 136, 110), width=2)
        d.rectangle([x0, y0, x1, y1], outline=(104, 104, 84), width=3)
    def panel(x0, y0, x1, y1): d.rectangle([x0, y0, x1, y1], fill=PK, outline=(92, 28, 26), width=4); d.rectangle([x0 + 9, y0 + 9, x1 - 9, y1 - 9], outline=(186, 118, 112), width=2)
    if kind == 'ddi': panel(30, 62, w - 30, 102); panel(30, 112, 116, 338); panel(w - 116, 112, w - 30, 338); door(130, 254); door(258, w - 130)
    elif kind == 'ddi4': panel(30, 62, w - 30, 100); [door(30 + i * 113.5, 30 + i * 113.5 + 111) for i in range(4)]
    elif kind == 'pan': [panel(30 + i * 228, 62, 254 + i * 228, 190) for i in range(2)]; [panel(30 + i * 228, 204, 254 + i * 228, 400) for i in range(2)]
    else:                      # 쪽문: 위 홍살·교창, 아래 두 짝 판문
        d.rectangle([20, 48, w - 20, 120], fill=(44, 48, 44)); [d.rectangle([x, 48, x + 8, 120], fill=(128, 42, 36)) for x in range(24, w - 20, 26)]; panel(30, 130, w - 30, 182)
        for x in range(60, w - 60, 66): d.ellipse([x, 142, x + 46, 170], outline=(214, 206, 188), width=4)
        d.rectangle([110, 196, w - 110, h - 26], fill=(74, 82, 66), outline=(48, 54, 44), width=6); d.line([w / 2, 196, w / 2, h - 26], fill=(40, 46, 38), width=5); panel(24, 196, 100, h - 26); panel(w - 100, 196, w - 24, h - 26)
    if kind[0] == 'd':         # 머름 + 고막이
        d.rectangle([0, 344, w, 392], fill=(118, 36, 32)); [d.rectangle([x, 358, x + 34, 378], fill=(206, 196, 180), outline=(84, 26, 24), width=3) for x in range(34, w - 50, 56)]
        im.paste(stones(w, 34, 3, 50, 70, [(150, 138, 126), (140, 128, 116)], (214, 206, 194), 1.6), (0, 392)); d.rectangle([0, 426, w, h], fill=(190, 182, 168)); [d.line([x, 426, x, h], fill=(140, 132, 120), width=2) for x in (150, 360)]
    for x in (0, w - 16): d.rectangle([x, 44, x + 16, h], fill=(120, 36, 32))
    return noise(im, 6)
WOOD, WOOD2 = (152, 108, 70), (108, 72, 46)
def sagoseok(im, d, y0, y1, x0=0, x1=512, n=12, rows=None, li=0):     # 사고석(네모 화강석 + 흰 줄눈) 띠
    d.rectangle([x0, y0, x1, y1], fill=(214, 212, 207)); rows = rows or max(2, round((y1 - y0) / 27)); rh = (y1 - y0) / rows; w = (x1 - x0) / n
    for r in range(rows):
        o = (r % 2) * w / 2
        for i in range(-1, n + 1):
            v = R.uniform(150, 186) + li * 14; a, b = max(x0, x0 + i * w + o + 3), min(x1, x0 + (i + 1) * w + o - 3)
            if b - a > 3: d.rectangle([a, y0 + r * rh + 3, b, y0 + (r + 1) * rh - 3], fill=(int(v + 3), int(v), int(v - 5)), outline=(134, 130, 125))
def bricks(im, y0, y1, x0, x1, cols, joint=(212, 208, 200), rows=None):
    im.paste(stones(x1 - x0, y1 - y0, rows or max(2, round((y1 - y0) / 11)), 34, 46, cols, joint, 2.2), (x0, y0))
GB, RB = [(126, 124, 118), (114, 113, 108), (138, 135, 128)], [(134, 84, 70), (122, 74, 62), (146, 94, 78)]
DB = [(74, 72, 72), (62, 61, 62), (86, 83, 80)]      # 화방벽 위 검은 벽돌 띠
def namu(kind):                # 단청 없는 흥복전 행각 한 칸(2.9×3.4m): hbw 서쪽 벽, hbe 동쪽 벽, hbd 판문, hbi 마당 쪽, hbg 맞배 끝벽, hbl 누마루 창
    w, h = 512, 448; im, d = new(w, h, WOOD); grain = lambda x0, y0, x1, y1: [d.line([x0, y, x1, y], fill=mix(WOOD, R.randint(-16, 10))) for y in range(int(y0), int(y1), 4)]; grain(0, 0, w, h); d.rectangle([0, 40, w, 48], fill=WOOD2)
    PL = (214, 208, 196)
    def win(x0, y0, x1, y1): d.rectangle([x0, y0, x1, y1], fill=(96, 56, 36), outline=WOOD2, width=6); d.line([(x0 + x1) / 2, y0, (x0 + x1) / 2, y1], fill=(60, 34, 22), width=5); [d.line([x0 + 8, y, x1 - 8, y], fill=(120, 74, 48), width=3) for y in range(int(y0) + 14, int(y1) - 6, 16)]
    def ddisal(x0, y0, x1, y1):
        d.rectangle([x0, y0, x1, y1], fill=(196, 178, 150), outline=WOOD2, width=6)
        for x in np.arange(x0 + 12, x1 - 6, 9): d.line([x, y0 + 6, x, y1 - 40], fill=(140, 92, 60), width=3)
        for y in (y0 + 20, (y0 + y1) / 2 - 20, y1 - 60): [d.line([x0 + 6, y + j * 7, x1 - 6, y + j * 7], fill=(140, 92, 60), width=2) for j in range(3)]
        d.rectangle([x0 + 6, y1 - 36, x1 - 6, y1 - 6], fill=(150, 94, 58), outline=WOOD2, width=2)
    if kind in ('hbw', 'hbe', 'hbn'):
        for a, b in ((22, 122), (390, 490)): d.rectangle([a, 58, b, 176], fill=PL, outline=WOOD2, width=4)
        win(146, 58, 366, 176); d.rectangle([0, 180, w, 198], fill=WOOD2); y = 200
        if kind == 'hbe': bricks(im, 200, 244, 0, w, RB); y = 244
        if kind == 'hbn': bricks(im, 200, 250, 0, w, DB, (206, 204, 204), 5); y = 250      # 북쪽 벽(거리뷰): 검은 벽돌 다섯 줄
        sagoseok(im, d, y, h - 34); d.rectangle([0, h - 34, w, h], fill=(184, 180, 172)); d.line([200, h - 34, 200, h], fill=(140, 136, 128), width=3)
    elif kind == 'hbd':
        d.rectangle([20, 50, w - 20, 88], fill=(60, 38, 28)); [d.rectangle([x, 50, x + 8, 88], fill=WOOD2) for x in range(30, w - 24, 26)]
        for a, b in ((40, 252), (260, 472)): d.rectangle([a, 100, b, h - 18], fill=(148, 86, 52), outline=WOOD2, width=7); [d.line([a + 8, y, b - 8, y], fill=(96, 56, 36), width=8) for y in (160, 236, 312, 388)]; [d.line([x, 106, x, h - 22], fill=(124, 72, 44), width=2) for x in range(a + 36, b, 38)]
    elif kind == 'hbi':
        for a, b in ((22, 96), (416, 490)): d.rectangle([a, 58, b, 330], fill=PL, outline=WOOD2, width=4)
        ddisal(112, 60, 254, 336); ddisal(258, 60, 400, 336); d.rectangle([0, 340, w, 356], fill=WOOD2); bricks(im, 356, h - 30, 0, w, GB); d.rectangle([0, h - 30, w, h], fill=(184, 180, 172))
    elif kind == 'hbg':
        bricks(im, 60, 214, 40, w - 40, GB); sagoseok(im, d, 214, h - 30, 40, w - 40, 10); d.rectangle([0, h - 30, w, h], fill=(184, 180, 172)); d.rectangle([34, 54, w - 34, h - 30], outline=(206, 202, 194), width=7)
    else: [ddisal(16 + i * 122, 60, 134 + i * 122, 330) for i in range(4)]; d.rectangle([0, 336, w, h], fill=(146, 88, 54)); [d.rectangle([18 + i * 122, 350, 132 + i * 122, h - 14], outline=WOOD2, width=5) for i in range(4)]
    for x in (0, w - 14): d.rectangle([x, 44, x + 14, 200 if kind in ('hbw', 'hbe', 'hbn') else h], fill=WOOD2)
    return noise(im, 6)
def dongung(inner=False):      # 동궁·소주방 바깥벽 한 칸(2.6×3.4m): 분홍 판벽 사이 작은 초록 창, 회색 벽돌 띠, 사고석(중광문 앞 거리뷰). inner = 아래가 붉은 판벽
    w, h = 512, 448; im, d = new(w, h, (112, 40, 35)); beam(d, w, 0, 44); PK = (198, 104, 100)
    for a, b in ((26, 158), (354, 486)): d.rectangle([a, 58, b, 206], fill=PK, outline=(70, 24, 22), width=5)
    d.rectangle([172, 58, 340, 206], fill=(104, 128, 104), outline=(64, 88, 72), width=6); d.line([256, 58, 256, 206], fill=(48, 66, 54), width=5)
    for a in (184, 266):
        d.rectangle([a, 84, a + 62, 194], fill=(58, 70, 58)); [d.line([x, 84, x, 194], fill=(128, 150, 122), width=3) for x in range(a + 6, a + 62, 9)]; [d.line([a, y, a + 62, y], fill=(128, 150, 122), width=3) for y in (100, 108, 134, 142, 170, 178)]
    if inner:
        d.rectangle([0, 210, w, 226], fill=(86, 30, 28)); [d.rectangle([a, 238, a + 226, h - 40], fill=(150, 62, 56), outline=(80, 26, 24), width=5) for a in (22, 264)]; d.rectangle([0, h - 28, w, h], fill=(184, 180, 172)); [d.rectangle([x, 44, x + 16, h], fill=(104, 36, 32)) for x in (0, w - 16)]; return noise(im, 6)
    d.rectangle([0, 210, w, 226], fill=(78, 28, 26)); bricks(im, 226, 268, 0, w, DB, (222, 216, 204), 4); sagoseok(im, d, 268, h - 26, n=10, li=1); d.rectangle([0, h - 26, w, h], fill=(184, 180, 172))
    for x in (0, w - 16): d.rectangle([x, 44, x + 16, 226], fill=(86, 32, 28))
    return noise(im, 6)
def rafterw():
    im, d = new(256, 128, (120, 72, 44))
    for x in range(0, 256, 64): d.rectangle([x + 14, 0, x + 50, 128], fill=(168, 106, 64)); d.rectangle([x + 14, 104, x + 50, 128], fill=(188, 126, 80))
    return noise(im, 6)
def plank():                   # 문 앞 나무 경사로
    im, d = new(256, 256, (150, 128, 104))
    for i in range(12): v = R.randint(-14, 12); d.rectangle([0, i * 21.3, 256, i * 21.3 + 19], fill=(150 + v, 128 + v, 104 + v)); d.line([0, i * 21.3 + 20, 256, i * 21.3 + 20], fill=(84, 68, 54), width=2)
    return noise(im, 7)
def plq(t):                     # 흰 바탕 검은 글씨 현판
    from PIL import ImageFont
    im, d = new(512, 208, (120, 44, 38)); d.rectangle([18, 16, 494, 192], fill=(226, 218, 200), outline=(60, 90, 74), width=6); f = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc', 132)
    for i, c in enumerate(t): d.text((106 + i * 150, 98), c, font=f, fill=(28, 26, 26), anchor='mm')
    return im
def gdoor():                   # 초록 판문(자경전 앞마당 쪽문)
    im, d = new(256, 256, (62, 104, 84))
    for x in range(0, 256, 42): d.line([x, 0, x, 256], fill=(42, 74, 60), width=3)
    for y in (30, 128, 222): d.rectangle([0, y - 9, 256, y + 9], fill=(50, 88, 71))
    return noise(im, 5)
def glat():                    # 취향교 일각문의 초록 살문
    im, d = new(256, 256, (40, 62, 54))
    for k in range(-256, 512, 26): d.line([k, 0, k + 256, 256], fill=(96, 138, 116), width=5); d.line([k + 256, 0, k, 256], fill=(96, 138, 116), width=5)
    for x in (0, 122): d.rectangle([x, 0, x + 134, 255], outline=(74, 112, 92), width=12)
    d.rectangle([0, 196, 256, 256], fill=(74, 112, 92)); return noise(im, 5)
def roof():                    # 기와 바탕(골) — 세로로 겹침 줄
    im, d = new(128, 256, (34, 37, 42))
    for y in range(0, 256, 16): c = R.randint(-8, 8); d.rectangle([0, y, 128, y + 15], fill=mix((38, 42, 48), c)); d.line([0, y, 128, y], fill=(18, 20, 23), width=3)
    return noise(im, 7)
def rib():
    im, d = new(64, 256, (58, 63, 70))
    for y in range(0, 256, 21): c = R.randint(-14, 16); d.rectangle([0, y, 64, y + 20], fill=mix((58, 63, 71), c)); d.line([0, y, 64, y], fill=(30, 33, 37), width=3)
    return noise(im, 8)
def rafter():                  # 처마 밑: 서까래(붉은 끝, 초록 몸)
    im, d = new(256, 128, (96, 58, 46))
    for x in range(0, 256, 64): d.rectangle([x + 14, 0, x + 50, 128], fill=(74, 118, 94)); d.rectangle([x + 14, 100, x + 50, 128], fill=(178, 92, 72)); d.line([x + 20, 0, x + 20, 128], fill=(110, 150, 122), width=4)
    return noise(im, 6)
def mak():                     # 막새(처마 끝)
    im, d = new(256, 64, (44, 47, 51))
    for x in range(0, 256, 64): d.ellipse([x + 10, 4, x + 54, 48], fill=(104, 108, 112), outline=(60, 63, 67), width=4); d.arc([x - 22, -10, x + 22, 60], 20, 160, fill=(82, 86, 90), width=9)
    return im
def wallbrick(): return noise(stones(512, 128, 8, 60, 76, [(158, 92, 74), (148, 82, 66), (168, 104, 84)], (206, 196, 184), 3), 6)       # 붉은 벽돌 담
def wallstone(): im, d = new(512, 256, (214, 212, 207)); sagoseok(im, d, 0, 256, n=13, rows=7); return noise(im, 6)  # 사고석 담
def ashlar(): return noise(stones(512, 256, [.27, .25, .25, .23], 110, 210, [(188, 186, 179), (177, 176, 170), (197, 194, 187)], (132, 130, 124), 2.2, 2), 9)  # 장대석(연못 벽)
def rubble(): return noise(stones(512, 256, 6, 40, 90, [(150, 144, 132), (134, 128, 118), (162, 154, 142)], (78, 74, 66), 3, 5), 10)
def slab(): return noise(stones(512, 512, 6, 120, 190, [(186, 180, 168), (176, 170, 160), (196, 188, 176)], (118, 112, 102), 2.6, 2), 8)    # 다리 바닥 돌
def brickfloor(): return noise(stones(512, 512, 12, 42.67, 42.67, [(98, 108, 120), (90, 100, 112), (106, 114, 124)], (70, 74, 80), 1.6, 0, 9), 6)
def granite(): return noise(new(128, 128, (188, 180, 168))[0], 12)
def grass():
    im, d = new(256, 256, (118, 128, 72))
    for _ in range(2600): x, y = R.random() * 256, R.random() * 256; c = R.choice([(98, 116, 60), (140, 142, 84), (112, 132, 66), (150, 140, 92)]); d.line([x, y, x + R.uniform(-3, 3), y - R.uniform(2, 6)], fill=c)
    return im
def water():
    r = np.random.default_rng(3); n = np.asarray(Image.fromarray((r.random((16, 16)) * 255).astype('u1')).resize((256, 256), 3)).astype(float); n = (n + np.roll(n, 128, 0) + np.roll(n, 128, 1)) / 3
    return Image.fromarray(np.stack([62 + n * .10, 92 + n * .12, 86 + n * .13], -1).clip(0, 255).astype('u1'))
def leaf():
    im, d = new(128, 128, (150, 150, 150))
    for _ in range(900): x, y = R.random() * 128, R.random() * 128; v = R.randint(90, 230); d.ellipse([x, y, x + 5, y + 4], fill=(v, v, v))
    return im
RANK = ['正一品', '從一品', '正二品', '從二品', '正三品', '從三品', '正四品', '正五品', '正六品', '正七品', '正八品', '正九品']
def ranks():
    im, d = new(768, 192, (170, 164, 152)); im = noise(im, 10); d = ImageDraw.Draw(im); F = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc', 44)
    for i, t in enumerate(RANK):
        for j, c in enumerate(t): d.text((i * 64 + 32, 34 + j * 56), c, font=F, fill=(58, 54, 48), anchor='mm')
    return im
def sago():        # 사고석 담(광화문~흥례문 사이 담 사진): 네모난 화강석 10줄 + 도드라진 흰 줄눈, 맨 밑은 장대석
    W, H = 1024, 512; im, d = new(W, H, (222, 219, 215)); base = 58; rh = (H - base) / 10
    for r in range(10):
        y = r * rh; n = 21; e = [0.] + [i * W / n + R.uniform(-5, 5) for i in range(1, n)] + [float(W)]; o = (r % 2) * W / n / 2 + R.uniform(-6, 6)
        for a, b in zip(e, e[1:]):
            v = R.uniform(164, 200); c = (int(v + R.uniform(0, 5)), int(v - 1), int(v - R.uniform(1, 6))); q = [a + 4 + o, y + 4, b - 4 + o, y + rh - 4]
            for dx in (0, -W):
                t = [q[0] + dx, q[1], q[2] + dx, q[3]]
                if t[2] < 0 or t[0] > W: continue
                d.rectangle(t, fill=c); d.line([t[0], t[3], t[2], t[3]], fill=(142, 138, 134), width=2); d.line([t[2], t[1], t[2], t[3]], fill=(150, 146, 142), width=2); d.line([t[0], t[1], t[2], t[1]], fill=(212, 209, 205), width=2)
                for _ in range(5): px, py = R.uniform(t[0], t[2]), R.uniform(t[1], t[3]); g = int(v - R.uniform(8, 30)); d.ellipse([px, py, px + 5, py + 4], fill=(g, g - 1, g - 3))
    d.rectangle([0, H - base, W, H], fill=(186, 183, 178)); d.line([0, H - base, W, H - base], fill=(128, 124, 120), width=3)
    for x in range(0, W, 256): d.line([x + 6, H - base, x + 6, H], fill=(140, 136, 132), width=3)
    return noise(im, 9)
def asphalt():
    im, d = new(256, 256, (84, 86, 89))
    for _ in range(2600): x, y = R.random() * 256, R.random() * 256; v = R.choice([64, 72, 98, 108]); d.rectangle([x, y, x + 1.6, y + 1.6], fill=(v, v + 1, v + 3))
    return noise(im, 5)
def buswin():      # 버스 옆면: 아래 차체색은 비우고 창문 띠만
    im, d = new(512, 128, (28, 33, 40))
    for x in range(0, 512, 64): d.rectangle([x + 4, 8, x + 60, 120], fill=(52, 64, 78)); d.polygon([(x + 10, 120), (x + 34, 8), (x + 46, 8), (x + 22, 120)], fill=(74, 90, 106))
    return im
def door():
    im, d = new(256, 256, (120, 40, 34))
    for x in range(0, 256, 32): d.line([x, 0, x, 256], fill=(84, 26, 22), width=3)
    for y in (24, 128, 226): d.rectangle([0, y - 8, 256, y + 8], fill=(104, 32, 28)); [d.ellipse([x + 12, y - 4, x + 20, y + 4], fill=(40, 34, 32)) for x in range(0, 256, 32)]
    return noise(im, 6)
def mats():
    M = lambda t, s, **k: dict(tex=t, t=s, **k)
    return dict(
        lat=M(bay('lat'), (3.9, 3.4)), oct=M(bay('oct'), (3.9, 3.4)), latw=M(bay('latw'), (3.9, 3.4)), inn=M(bay('in'), (3.9, 3.4)), **{k: M(namu(k), (2.9, 3.4)) for k in ('hbw', 'hbe', 'hbn', 'hbd', 'hbi', 'hbg', 'hbl')}, dg=M(dongung(), (2.6, 3.4)), dgi=M(dongung(True), (2.6, 3.4)), plank=M(plank(), (2.2, 2.2)), plq1=M(plq('門光重'), (1, 1)), plq2=M(plq('門謨貽'), (1, 1)), rafterw=M(rafterw(), (1.44, 1.4), two=True), glat=M(glat(), (2, 2)), gdoor=M(gdoor(), (1.1, 2.6)), gbrick=M(stones(256, 256, 16, 34, 46, GB, (212, 208, 200), 2.4), (1.1, 1.1)), rbrick=M(stones(256, 256, 16, 34, 46, RB, (206, 198, 188), 2.4), (1.1, 1.1)), **{k: M(ddi(k), (3.9, 3.4)) for k in ('ddi', 'ddi4', 'pan', 'jjok')},
        roof=M(roof(), (1, 2.6), rough=.8), rib=M(rib(), (.5, 2.6), rough=.75), rafter=M(rafter(), (1.44, 1.4), two=True), mak=M(mak(), (1.44, .36), rough=.8),
        brick=M(wallbrick(), (3.2, .8)), asph=M(asphalt(), (6, 6), rough=.95), buswin=M(buswin(), (12, 1.1), rough=.25), sago=M(sago(), (5.6, 2.9)), wstone=M(wallstone(), (3.4, 1.7)), ashlar=M(ashlar(), (4.4, 2.2)), rubble=M(rubble(), (3.2, 1.6)), slab=M(slab(), (4.6, 4.6)), bfloor=M(brickfloor(), (3.6, 3.6)),
        gran=M(granite(), (1.5, 1.5)), grass=M(grass(), (3, 3), rough=1), water=M(water(), (14, 14), rough=.12, metal=.05), wshal=dict(M(water(), (9, 9), rough=.1), alpha=.55), leaf=M(leaf(), (2, 2), rough=1), rank=M(ranks(), (1, 1)), door=M(door(), (2, 2)),
        paint=dict(rough=.85), dark=dict(col='#17181a', rough=1))

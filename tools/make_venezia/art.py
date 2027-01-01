# 외벽·바닥·유리 무늬(1024px). 색과 줄눈 간격은 거리뷰에서 재었다. tex() → {이름: (그림, (가로 m, 세로 m), 투명 0·1·2)}
import numpy as np, random, math
from PIL import Image, ImageDraw, ImageFilter
from signart import font
R = np.random.default_rng(7); N = 1024
def fbm(h, w, cells=(4, 9, 21, 60), amp=(1, .6, .4, .3)):  # 이어 붙는 얼룩
    o = np.zeros((h, w))
    for c, a in zip(cells, amp): g = R.random((c, c)); g = np.pad(g, 2, mode='wrap'); im = Image.fromarray((g * 255).astype(np.uint8)).resize((w * (c + 4) // c, h * (c + 4) // c), Image.BICUBIC); q = np.asarray(im, float) / 255; y, x = h * 2 // c, w * 2 // c; o += a * (q[y:y + h, x:x + w] - .5)
    return o / sum(amp)
def base(c, grain=6, blot=10, h=N, w=N):
    return np.array(c, float)[None, None] + R.normal(0, grain, (h, w, 1)) + fbm(h, w)[..., None] * blot * 2
def granite(c, h=N, w=N, k=1.0):                          # 화강석 알갱이: 검은 운모, 흰 장석, 분홍 장석
    a = base(c, 5, 7, h, w)
    for p, col, s in ((.05, (-52, -48, -44), 1), (.07, (24, 24, 22), 1), (.06, (16, -4, -8), 2), (.02, (-34, -34, -30), 2)):
        m = R.random((h // s, w // s)) < p; m = np.repeat(np.repeat(m, s, 0), s, 1); m = np.pad(m, ((0, h - m.shape[0]), (0, w - m.shape[1])), mode='wrap'); a += m[..., None] * np.array(col) * k
    return a
def slabs(a, nx, ny, tone=7, joint=(-46, -40, -36), jw=2, off=False, hi=10):      # 판 나눔: 판마다 색이 조금씩 다르고 줄눈은 어둡다
    h, w = a.shape[:2]
    for j in range(ny):
        for i in range(-1 if off and j % 2 else 0, nx):
            x0 = (i + (.5 if off and j % 2 else 0)) * w / nx; x1 = x0 + w / nx; y0, y1 = int(j * h / ny), int((j + 1) * h / ny); t = R.normal(0, tone); X0, X1 = int(max(0, x0)), int(min(w, x1)); a[y0:y1, X0:X1] += t
            if x0 >= 0: a[y0:y1, X0:X0 + jw] += joint; a[y0:y1, X0 + jw:X0 + jw + 1] += hi
        a[y0:y0 + jw] += joint; a[y0 + jw:y0 + jw + 1] += hi
    return a
im_ = lambda a: Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def sky(h, w, top, bot, mir=True):                        # 유리에 비친 하늘과 건물
    y = np.linspace(0, 1, h)[:, None, None]; a = np.array(top, float) * (1 - y) + np.array(bot, float) * y; a = np.repeat(a, w, 1) + fbm(h, w, (3, 6, 12, 24))[..., None] * 40
    if mir:
        im = im_(a); d = ImageDraw.Draw(im, 'RGBA')
        for _ in range(9): x = R.integers(0, w); q = R.integers(w // 14, w // 5); yy = R.integers(h // 4, h * 3 // 4); d.rectangle([x, yy, x + q, h], fill=(70, 84, 92, 46)); [d.line([(x, v), (x + q, v)], fill=(210, 220, 224, 26)) for v in range(yy, h, 14)]
        for _ in range(5): x = R.integers(0, w); d.polygon([(x, h), (x + w * .12, 0), (x + w * .2, 0), (x + w * .08, h)], fill=(255, 255, 255, 20))
        a = np.asarray(im.filter(ImageFilter.GaussianBlur(1.2)), float)
    return a
def shop_in(d, x0, y0, x1, y1, kind):                     # 가게 안: 천장 등, 진열대, 벽
    w, h = x1 - x0, y1 - y0; c = [(74, 62, 48), (58, 66, 70), (86, 78, 66), (50, 48, 52)][kind % 4]
    for i in range(int(h)): t = i / h; d.line([(x0, y0 + i), (x1, y0 + i)], fill=tuple(int(v * (1.25 - .55 * abs(t - .35) - .25 * t)) for v in c))
    for i in range(5): X = x0 + w * (i + .5) / 5; d.ellipse([X - w * .03, y0 + h * .07, X + w * .03, y0 + h * .1], fill=(255, 240, 205))
    for s in range(3):
        Y = y0 + h * (.38 + .2 * s); d.rectangle([x0 + w * .05, Y, x1 - w * .05, Y + h * .018], fill=(168, 152, 130)); X = x0 + w * .07
        while X < x1 - w * .1: q = w * R.uniform(.02, .05); k = h * R.uniform(.05, .13); d.rectangle([X, Y - k, X + q, Y], fill=tuple(int(v) for v in (lambda b_: np.clip(b_ + R.normal(0, 16, 3), 40, 215))(R.uniform(70, 175)))); X += q + w * .012
    d.polygon([(x0, y1), (x0 + w * .3, y0), (x0 + w * .42, y0), (x0 + w * .12, y1)], fill=tuple(min(255, int(v * 1.25 + 14)) for v in c))
def tex():
    random.seed(5); T = {}; A = lambda k, a, m, t=0: T.__setitem__(k, (a if isinstance(a, Image.Image) else im_(a), m, t))
    A('pg', slabs(granite((217, 184, 171)), 6, 12), (7.2, 7.2)); A('pl', slabs(granite((236, 221, 213), k=.8), 6, 12, 4), (7.2, 7.2)); A('pgd', slabs(granite((192, 156, 143)), 6, 12, 6), (7.2, 7.2)); A('pls', granite((217, 187, 176)), (7.2, 7.2))
    a = granite((220, 194, 182)); n = fbm(N, N, (10, 24, 50, 110), (1, 1, .9, .7)); gy, gx = np.gradient(n); a += ((gy + gx * .6) * 2600).clip(-60, 60)[..., None]; A('ro', slabs(a, 4, 4, 9, (-80, -72, -68), 9), (2.4, 2.4))      # 거친돌
    A('wt', slabs(base((228, 224, 217), 2.2, 3), 6, 12, 1.6, (-26, -34, -36), 2, hi=2), (7.2, 7.2)); A('tw', slabs(base((217, 217, 215), 2.5, 4), 6, 12, 2.2, (-30, -31, -32), 2, hi=3), (7.2, 7.2)); A('tb', slabs(base((205, 194, 176), 2.5, 4), 6, 12, 2.4, (-30, -31, -32), 2, hi=3), (7.2, 7.2)); A('tg', slabs(base((196, 184, 176), 2.5, 4), 6, 12, 2.6, (-30, -30, -30), 2, hi=3), (7.2, 7.2))
    A('mt', slabs(base((182, 187, 191), 1.5, 5), 4, 6, 3, (-52, -50, -48), 3, hi=14), (6, 7.2)); A('mw', slabs(base((212, 214, 215), 1.5, 4), 4, 8, 2, (-44, -42, -40), 2, hi=8), (6.8, 5))
    A('gl', sky(N, N, (152, 178, 190), (78, 100, 104)), (14, 10)); A('gt', sky(N, N, (168, 200, 206), (104, 138, 142)), (14, 10)); A('gd', sky(N, N, (74, 84, 92), (38, 42, 46)), (14, 10)); A('gb', sky(N, N, (92, 150, 214), (44, 92, 158)), (8, 12))
    # 아파트 창띠: 여섯 줄, 한 줄 = 9.6 × 1.6m (칸 1.2m): 옥색 유리, 어두운 여닫이 짝, 아래 고정창 한 단
    im = Image.new('RGB', (N, N)); d = ImageDraw.Draw(im); H = N / 6; W8 = N / 8
    for j in range(6):
        y0 = j * H; op = random.sample(range(8), 2); ref = sky(int(H) + 2, N, (176, 212, 212), (96, 146, 148)); im.paste(im_(ref), (0, int(y0)))
        for i in range(8):
            x = i * W8
            if i in op:
                for s in (0, 1): d.rectangle([x + s * W8 / 2 + 4, y0 + 8, x + (s + 1) * W8 / 2 - 4, y0 + H * .7], fill=random.choice([(52, 66, 70), (66, 82, 86), (44, 54, 60)])); d.rectangle([x + s * W8 / 2 + 3, y0 + 7, x + (s + 1) * W8 / 2 - 3, y0 + H * .7], outline=(214, 216, 214), width=3)
            elif random.random() < .4: d.rectangle([x, y0, x + W8, y0 + H], fill=tuple(int(v) for v in np.array(random.choice([(120, 172, 174), (146, 194, 196), (98, 150, 154), (180, 206, 204)]))))
            if i not in op and random.random() < .5: d.polygon([(x, y0 + H * .7), (x + W8 * .5, y0), (x + W8 * .8, y0), (x + W8 * .3, y0 + H * .7)], fill=(190, 220, 220))
            if random.random() < .25: d.rectangle([x + 4, y0 + 8, x + W8 * .45, y0 + H * .66], fill=(222, 224, 218))      # 커튼
        for i in range(9): X = i * W8; d.rectangle([X - 3, y0, X + 3, y0 + H], fill=(226, 228, 226)); d.line([(X + 4, y0), (X + 4, y0 + H)], fill=(120, 130, 130))
        d.rectangle([0, y0 + H * .71, N, y0 + H * .71 + 6], fill=(230, 232, 230)); d.rectangle([0, y0, N, y0 + 6], fill=(206, 208, 206)); d.rectangle([0, y0 + H - 8, N, y0 + H], fill=(232, 233, 231)); d.line([(0, y0 + H * .71 + 7), (N, y0 + H * .71 + 7)], fill=(96, 120, 122), width=2)
    A('win', im, (9.6, 9.6))
    im = Image.new('RGB', (N, N)); d = ImageDraw.Draw(im)      # 가게 안 네 가지(한 칸 6 × 4m)
    for k in range(4): shop_in(d, (k % 2) * 512, (k // 2) * 512, (k % 2) * 512 + 512, (k // 2) * 512 + 512, k)
    A('shop', im.filter(ImageFilter.GaussianBlur(2.4)), (12, 8)); im = Image.new('RGB', (N, 512)); d = ImageDraw.Draw(im)
    A('fan', im, (2, 1)); d.rectangle([0, 0, N, 512], fill=(226, 226, 220)); d.ellipse([60, 46, 480, 466], fill=(92, 94, 94)); [d.ellipse([270 - r, 256 - r, 270 + r, 256 + r], outline=(206, 206, 200), width=4) for r in range(20, 210, 15)]; [d.line([(270, 256), (270 + 205 * math.cos(t), 256 + 205 * math.sin(t))], fill=(206, 206, 200), width=5) for t in np.linspace(0, 2 * math.pi, 13)]; [d.line([(560, y), (990, y)], fill=(170, 170, 166), width=5) for y in range(70, 450, 24)]; d.rectangle([0, 0, N - 1, 511], outline=(160, 160, 156), width=8)
    a = base((200, 172, 158), 7, 12); x = 0                  # 세로 줄무늬 거친 콘크리트(6m마다 민판)
    while x < N * .84:
        q = int(R.integers(5, 13)); e = (R.random(N // 32) < .8).repeat(32)[:N]; dk = R.uniform(-58, -26); a[e, x:x + q] += dk; a[e, x + q:x + q + 3] += 20; x += q + int(R.integers(6, 15))
    a[:, int(N * .84):int(N * .84) + 5] -= 50; a[:, -5:] -= 50; A('rib', a, (6.2, 2.4))
    a = base((214, 200, 188), 8, 8)
    for j in range(8):
        for i in range(8): y0, x0 = j * 128, i * 128; q = np.indices((128, 128)).astype(float) / 128; sh = (np.minimum(np.minimum(q[0], 1 - q[0]), np.minimum(q[1], 1 - q[1])) * 6).clip(0, 1); a[y0:y0 + 128, x0:x0 + 128] += ((sh - 1) * 78 + (1 - q[0]) * 16 - 6 + R.normal(0, 6))[..., None]
    A('blk', a, (3.2, 2.4))
    a = base((156, 110, 84), 7, 10); A('brick', slabs(slabs(a, 8, 16, 14, (-50, -44, -40), 3, True), 1, 1, 0, (0, 0, 0)), (1.8, 1.8))
    a = slabs(base((204, 201, 194), 5, 7), 8, 8, 5, (-34, -34, -32), 2)      # 광장 판석: 짙은 네모 띠 무늬
    def ringq(x0, y0, x1, y1, t, c): a[y0:y0 + t, x0:x1] = c; a[y1 - t:y1, x0:x1] = c; a[y0:y1, x0:x0 + t] = c; a[y0:y1, x1 - t:x1] = c
    g = lambda: np.array((118, 118, 118), float); ringq(300, 300, 724, 724, 64, g()); a[420:604, 420:604] = np.array((206, 170, 152), float); a[0:60] = g(); a[:, 0:60] = g(); a += R.normal(0, 4, (N, N, 1)); a = slabs(a, 8, 8, 2, (-22, -22, -20), 2); A('paver', a, (4.6, 4.6))
    A('gran', slabs(base((206, 202, 194), 5, 6), 8, 8, 5, (-30, -30, -30), 2), (4.8, 4.8)); A('grand', slabs(base((122, 122, 124), 5, 6), 8, 8, 5, (-26, -26, -26), 2), (4.8, 4.8)); a = slabs(base((206, 198, 186), 5, 6), 8, 8, 4, (-28, -28, -28), 2)
    for j in range(8):
        for i in range(8): (i + j) % 2 and a[j * 128 + 3:j * 128 + 127, i * 128 + 3:i * 128 + 127].__iadd__(np.array((6, -28, -46), float))
    A('chk', a, (4.8, 4.8)); A('tile', slabs(granite((132, 118, 110), k=.5), 8, 8, 6, (-30, -28, -26), 2), (4.8, 4.8))
    a = base((92, 93, 96), 9, 9); m = R.random((N, N)) < .06; a[m] += 34; A('asphalt', a, (6, 6)); A('conc', base((172, 169, 163), 6, 12), (6, 6)); a = base((98, 126, 66), 16, 20); A('grass', a, (6, 6)); A('soil', base((132, 104, 78), 14, 14), (5, 5)); A('roofc', slabs(base((206, 204, 198), 4, 7), 4, 4, 3, (-20, -20, -20), 2), (8, 8))
    a = np.zeros((N, N, 3)); a[:] = (52, 54, 56); [a.__setitem__((slice(None), slice(x, x + 20)), (134, 136, 136)) for x in range(0, N, 64)]; a[::128] = (150, 152, 152); A('grate', a, (1.2, 1.2))
    im = im_(slabs(base((226, 224, 218), 2, 3), 4, 8, 1.5, (-30, -30, -30), 2)); d = ImageDraw.Draw(im); [(d.ellipse([x - 26, y - 26, x + 26, y + 26], fill=(250, 248, 236), outline=(176, 176, 172), width=4)) for x, y in ((256, 192), (768, 704))]; A('ceil', im, (6, 6))
    a = slabs(base((150, 166, 158), 4, 6), 8, 8, 4, (-54, -54, -52), 3); a[:, ::1].__getitem__((slice(None), slice(384, 640))).__isub__(np.array((44, 44, 42), float)); A('gceil', a, (6.4, 6.4))
    a = base((214, 204, 180), 3, 4); [a.__setitem__((slice(y, y + 6), slice(None)), np.array((168, 156, 132), float)) for y in range(0, N, 42)]; A('sof', a, (3.2, 3.2))
    a = base((120, 92, 68), 8, 10); q = np.indices((N, N)); c = (np.abs(q[0] - 512) + np.abs(q[1] - 512)); s = (c // 40) % 2; a[s == 1] -= 46; a[(c % 40) < 4] -= 40; A('lat', a, (2.4, 2.4))
    a = np.zeros((N, N, 3)); a[:] = (206, 206, 200); [a.__setitem__((slice(None), slice(x, x + 512)), np.array((120, 72, 66), float)) for x in range(512, N, 1024)]; A('strp', granite((0, 0, 0), k=.35) * .5 + a, (4.8, 2.4)); a = np.zeros((N, N, 3)); a[:] = (196, 192, 190); a[:, 330:620] = (208, 158, 146); a[:, 820:1000] = (206, 166, 154); A('strg', a + R.normal(0, 15, (N, N, 1)) + fbm(N, N)[..., None] * 24, (9, 3))
    im = im_(base((224, 184, 148), 4, 7)); d = ImageDraw.Draw(im); d.rectangle([512, 0, N, N], fill=(156, 66, 48))      # 데크 밑 뒷벽: 루버창 셋 / 붉은 벽에 흰·살구 나무
    def lv(x0, y0, x1, y1): d.rectangle([x0, y0, x1, y1], fill=(70, 66, 62), outline=(176, 168, 158), width=6); [d.line([(x0 + 7, y), (x1 - 7, y)], fill=(142, 134, 126), width=5) for y in range(y0 + 12, y1 - 4, 13)]
    [lv(20 + i * 164, 250, 160 + i * 164, 900) for i in range(3)]; [lv(530 + i * 160, 60, 672 + i * 160, 360) for i in range(3)]
    for cx, h, c in ((570, 360, (236, 226, 212)), (668, 290, (222, 168, 128)), (746, 250, (222, 168, 128)), (832, 290, (222, 168, 128)), (900, 320, (222, 168, 128)), (976, 380, (236, 226, 212))):
        def br(x, y, a, l, w, n):
            X, Y = x + l * math.cos(a), y - l * math.sin(a); d.line([(x, y), (X, Y)], fill=c, width=int(w)); n and [br(x + (X - x) * f, y + (Y - y) * f, a + s * .62, l * .62, w * .62, n - 1) for f, s in ((.45, 1), (.62, -1), (.98, .25))]
        br(cx, 990, math.pi / 2, h * .52, h * .07, 2)
    A('back', im, (12, 5))
    def al(w, h, c=(190, 193, 195, 0)): im = Image.new('RGBA', (w, h), c); return im, ImageDraw.Draw(im)
    im, d = al(N, 512, (30, 30, 32, 0)); c = (30, 30, 32, 255)      # 주철 덩굴 울타리 한 칸(3.5 × 1.75m)
    def spiral(x, y, r, a0, t, w): P = [(x + r * (1 - i / 40) * math.cos(a0 + t * i * .2), y + r * (1 - i / 40) * math.sin(a0 + t * i * .2)) for i in range(38)]; d.line(P, fill=c, width=w)
    d.line([(N * i / 60, 74 - 44 * math.sin(math.pi * i / 60) ** .8) for i in range(61)], fill=c, width=15); d.rectangle([0, 470, N, 486], fill=c); d.rectangle([0, 130, N, 139], fill=c)
    for i in range(1, 22): x = N * i / 22; d.rectangle([x - 5, 138, x + 5, 476], fill=c); d.rectangle([x - 4, 74 - 44 * math.sin(math.pi * i / 22) ** .8, x + 4, 138], fill=c)
    for s in (0, 1):
        for y, r in ((190, 44), (280, 50), (376, 46)): x = 66 if not s else N - 66; spiral(x, y, r, math.pi / 2, 1 if s else -1, 9); spiral(x + (36 if not s else -36), y + 44, r * .6, 0, -1 if s else 1, 7)
    for x in (230, 400, 624, 794): spiral(x, 92, 34, 0, 1, 7); spiral(x + 50, 92, 26, math.pi, -1, 6)
    d.rectangle([0, 60, 22, 512], fill=c); d.rectangle([N - 22, 60, N, 512], fill=c); A('iron', im, (3.5, 1.75), 1)
    im, d = al(N, N, (190, 196, 190, 0)); d.rectangle([0, 0, N, N], fill=(206, 224, 222, 74)); [d.polygon([(x, N), (x + 220, 0), (x + 330, 0), (x + 110, N)], fill=(255, 255, 255, 40)) for x in (60, 560)]; A('clr', im, (4, 3), 2)
    im = im_(base((150, 48, 42), 9, 12)); A('red', im, (4, 4)); a = base((96, 124, 58), 22, 26); m = fbm(N, N, (30, 60, 110, 200)); a += (m * 160)[..., None]; A('ivy', a, (3, 3))
    a = base((236, 190, 60), 4, 4); q = np.indices((N, N)); a[((q[0] + q[1]) // 128) % 2 == 0] = (34, 34, 34); A('haz', a, (1, 1))
    return T
if __name__ == '__main__':
    T = tex(); W = Image.new('RGB', (1960, 1500), (90, 100, 130)); x = y = h = 0
    for k, (im, _, a) in T.items():
        q = im.copy(); q.thumbnail((240, 240))
        if x + q.width > 1960: x = 0; y += h + 4; h = 0
        W.paste(q.convert('RGB'), (x, y), q if a else None); ImageDraw.Draw(W).text((x + 4, y + 4), k, fill=(255, 0, 255), font=font('MO', 22)); x += q.width + 4; h = max(h, q.height)
    W.save('/home/claude/venezia/tex.png'); print(len(T))

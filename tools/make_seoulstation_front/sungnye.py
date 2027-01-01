# 숭례문 — 복구 뒤(2013~) 사진의 비례로 새로 만든 모델. 단위 m, 자리표 u=정면에서 보아 왼→오른(북서→남동), v=정면(남서) +, y=육축 바닥 0
# 육축(무사석·홍예·누혈·전돌 여장) · 문루 5×2칸 중층 · 다포 공포 · 서까래/부연 · 기왓골 · 양성바름 마루 · 취두/용두/잡상 · 현판 · 홍예 천장 용 그림 · 좌우 성벽
import io as _io, zlib
from PIL import Image, ImageDraw, ImageFont, ImageFilter
cr2 = lambda a, b: float(a[0] * b[1] - a[1] * b[0]); RG = random.Random(1398); HX = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
def _put(k, im, size, q=92): bb = _io.BytesIO(); im.save(bb, 'WEBP', quality=q); TX[k] = (bb.getvalue(), size)
def _grain(im, a, s=1, seed=1):
    r = np.random.default_rng(seed); A = np.asarray(im.convert('RGB')).astype(np.float32); h, w = A.shape[:2]; n = r.normal(0, 1, (h // s + 1, w // s + 1)); n = np.kron(n, np.ones((s, s)))[:h, :w]; return Image.fromarray(np.clip(A + n[..., None] * a, 0, 255).astype(np.uint8))
def _stain(im, a, seed, iso=False):                                  # 넓은 얼룩과 흘러내린 물때
    r = np.random.default_rng(seed); A = np.asarray(im).astype(np.float32); h, w = A.shape[:2]; n = gaussian_filter(r.normal(0, 1, (h, w)), (h / 14, h / 14 if iso else w / 60), mode='wrap'); n /= n.std(); m = gaussian_filter(r.normal(0, 1, (h, w)), (h / 30, h / 30 if iso else w / 90), mode='wrap'); m /= m.std(); return Image.fromarray(np.clip(A * (1 + a * n[..., None] * .6 + a * m[..., None] * .5), 0, 255).astype(np.uint8))
def _ashlar(w, h, courses, lens, pal, seed, white=None, gap=2, rel=10):      # 돌쌓기: 줄 높이·돌 길이·색 모두 들쭉날쭉. white(x비율, y비율)→새 흰 돌일 확률
    r = random.Random(seed); im = Image.new('RGB', (w, h), HX('#5b5245')); d = ImageDraw.Draw(im); hs = [r.uniform(.84, 1.16) for _ in range(courses)]; t = sum(hs); y = 0
    for c in hs:
        y1 = y + c / t * h; x = -r.uniform(0, lens[1])
        while x < w:
            x1 = x + r.uniform(*lens); q = HX(r.choice(pal)); k = r.uniform(.9, 1.1)
            if white and r.random() < white((x + x1) / 2 / w, (y + y1) / 2 / h): q = HX(r.choice(['#e3dfd4', '#d9d5c9', '#ebe8df'])); k = r.uniform(.95, 1.03)
            q = tuple(min(255, int(v * k)) for v in q); j = [r.uniform(-1.4, 1.4) for _ in range(8)]; P = [(x + gap + j[0], y + gap + j[1]), (x1 - gap + j[2], y + gap + j[3]), (x1 - gap + j[4], y1 - gap + j[5]), (x + gap + j[6], y1 - gap + j[7])]
            d.polygon(P, fill=q); d.line([P[3], P[0], P[1]], fill=tuple(min(255, v + rel) for v in q), width=2); d.line([P[1], P[2], P[3]], fill=tuple(max(0, v - rel * 2) for v in q), width=2)
            for _ in range(int((x1 - x) * (y1 - y) / 260)): a, b_ = r.uniform(x + 3, max(x + 4, x1 - 4)), r.uniform(y + 3, max(y + 4, y1 - 4)); s = r.choice([-16, -10, 9, 14]); d.ellipse((a, b_, a + r.uniform(1, 4), b_ + r.uniform(1, 3)), fill=tuple(max(0, min(255, v + s)) for v in q))
            x = x1
        y = y1
    return im
OLD = ['#a8987c', '#9a8a6e', '#b7a88c', '#8a7a60', '#c2b59a', '#a39274', '#776950', '#b0a083', '#94866f']; NEW = ['#dcd9d0', '#d2cec4', '#e6e3db', '#c9c5ba', '#dfdcd4']
G1, G2, GK, BL, RD_, WH, YE = '#2f7d5c', '#173f34', '#0f201d', '#2f55b8', '#a8402c', '#e6ebe2', '#d9a53a'
def gate_textures():
    _put('sn_base', _grain(_stain(_ashlar(3072, 768, 11, (80, 250), OLD, 3, lambda x, y: .55 if x > .87 else .06 if x > .7 else .03, 2), .11, 5), 5, 1, 2), (33.8, 8.4), 94)
    _put('sn_side', _grain(_stain(_ashlar(1536, 768, 11, (90, 260), OLD, 8), .1, 6), 5, 1, 3), (16.9, 8.4))
    _put('sn_wall', _grain(_stain(_ashlar(2048, 1024, 26, (52, 130), NEW, 11, None, 2, 8), .05, 7), 4, 1, 4), (17, 8.5))
    _put('sn_mix', _grain(_stain(_ashlar(2048, 1024, 26, (52, 130), NEW + OLD[:6], 12, None, 2, 8), .08, 8), 4, 1, 5), (17, 8.5))
    _put('sn_arch', _grain(_stain(Image.new('RGB', (512, 512), HX('#b9ac94')), .09, 9, True), 8, 1, 6), (3, 3)); _put('sn_cap', _grain(_stain(Image.new('RGB', (256, 256), HX('#dcdad2')), .05, 10, True), 5, 1, 7), (2, 2))
    # 전돌 여장: 회색 전돌 + 흰 줄눈
    im = Image.new('RGB', (1024, 512), HX('#eceae3')); d = ImageDraw.Draw(im)
    for j in range(16):
        for i in range(-1, 12): x = i * 93 + (46 if j % 2 else 0); c = RG.choice(['#9f9c93', '#8d8a82', '#b1aea4', '#a6a298']); d.rectangle((x + 4, j * 32 + 8, x + 88, j * 32 + 27), fill=HX(c))
    _put('sn_brick', _grain(im, 5, 1, 8), (4.0, 1.5))
    # 암키와 바닥: 겹친 선
    im = Image.new('RGB', (256, 512), HX('#4a4d50')); d = ImageDraw.Draw(im)
    for j in range(8): y = j * 64; d.rectangle((0, y, 256, y + 64), fill=HX(RG.choice(['#4b4e51', '#45484b', '#515457']))); d.rectangle((0, y + 54, 256, y + 64), fill=HX('#26282a')); d.line((0, y + 2, 256, y + 2), fill=HX('#6b6f72'), width=4)
    _put('sn_tile', _grain(im, 6, 1, 9), (1.2, 2.2))
    im = Image.new('RGB', (128, 512), HX('#5a5d60')); d = ImageDraw.Draw(im)
    for j in range(8): y = j * 64; d.rectangle((0, y, 128, y + 64), fill=HX(RG.choice(['#5d6063', '#54575a', '#66696c', '#5f6265']))); d.rectangle((0, y + 58, 128, y + 64), fill=HX('#2e3032'))
    _put('sn_rib', _grain(im, 6, 1, 10), (.5, 2.9)); _put('sn_plas', _grain(_stain(Image.new('RGB', (512, 256), HX('#eceae2')), .03, 11), 3, 1, 11), (6, 1.5))
    # 단청: 창방(머리초 + 가운데 뇌록 긋기)
    def curl(d, x, y, r, c, w, t0=0, sg=1, n=1.7): P = [(x + cos(t0 + sg * a) * r * (1 - a / (n * 2 * pi) * .92), y + sin(t0 + sg * a) * r * (1 - a / (n * 2 * pi) * .92)) for a in np.linspace(0, n * 2 * pi, 40)]; d.line(P, fill=HX(c), width=w, joint='curve')
    def flower(d, x, y, r):
        for c, k in ((G2, 1.0), (G1, .93)): d.ellipse((x - r * k, y - r * k, x + r * k, y + r * k), fill=HX(c))
        for i in range(8):
            a = i * pi / 4; p, q = x + cos(a) * r * .62, y + sin(a) * r * .62; s = r * .31; d.ellipse((p - s, q - s, p + s, q + s), fill=HX(BL if i % 2 else G1), outline=HX(GK), width=3); curl(d, p, q, s * .74, WH if i % 2 else '#7fc8a0', max(2, int(r * .035)), a, 1, 1.2)
        for c, k in ((GK, .42), (G1, .37), (GK, .24), (YE, .19), (RD_, .1)): d.ellipse((x - r * k, y - r * k, x + r * k, y + r * k), fill=HX(c))
    def beam(w, h, k):
        im = Image.new('RGB', (w, h), HX(G2)); d = ImageDraw.Draw(im); L_ = int(h * 2.7)
        for s in (0, 1):
            X_ = (lambda v: v) if not s else (lambda v: w - v)
            for i, c in enumerate([GK, BL, WH, G1, GK, RD_, WH, G1]): a, b_ = sorted((X_(h * .08 * i), X_(h * .08 * (i + 1)))); d.rectangle((a, 0, b_, h), fill=HX(c))
            flower(d, X_(h * 1.16), h / 2, h * .47); flower(d, X_(h * 2.02), h / 2, h * .36)
            for i, c in enumerate([GK, BL, WH, G1, GK, WH]): q = h * (2.44 + i * .1); d.line([(X_(q), 0), (X_(q + h * .22), h / 2), (X_(q), h)], fill=HX(c), width=int(h * .1), joint='curve')
        d.rectangle((L_ + h * .5, h * .14, w - L_ - h * .5, h * .86), fill=HX(GK), outline=HX(k), width=max(3, h // 22)); d.rectangle((L_ + h * .62, h * .26, w - L_ - h * .62, h * .74), fill=HX('#20463c')); d.rectangle((0, 0, w, h * .05), fill=HX(WH)); d.rectangle((0, h * .95, w, h), fill=HX(GK)); return im
    _put('sn_beam', beam(1536, 160, WH), (1, 1)); _put('sn_beam2', beam(1280, 160, BL), (1, 1))
    im = Image.new('RGB', (512, 64), HX(G1)); d = ImageDraw.Draw(im); [(d.ellipse((i * 64 + 6, 8, i * 64 + 58, 56), fill=HX(RD_ if i % 2 else BL), outline=HX(WH), width=4), d.ellipse((i * 64 + 22, 22, i * 64 + 42, 42), fill=HX(YE))) for i in range(8)]; _put('sn_pyung', im, (2.6, .26))
    # 첨차·살미 옆면: 녹색 테두리 + 흰 줄 + 먹 + 소용돌이 끝
    im = Image.new('RGB', (512, 128), HX(G1)); d = ImageDraw.Draw(im); d.rectangle((92, 20, 420, 108), fill=HX(WH)); d.rectangle((100, 28, 412, 100), fill=HX(GK)); d.rectangle((120, 44, 392, 84), fill=HX('#2b5d4f'))
    for x in (46, 466): d.ellipse((x - 42, 20, x + 42, 104), fill=HX(GK)); curl(d, x, 62, 34, '#5fc090', 7)
    _put('sn_cheom', im, (1, 1)); im = Image.new('RGB', (128, 128), HX(G1)); d = ImageDraw.Draw(im); d.rectangle((10, 10, 118, 118), fill=HX(GK)); curl(d, 64, 64, 42, '#5fc090', 9); _put('sn_soro', im, (1, 1))
    im = Image.new('RGB', (256, 256), HX('#14302a')); d = ImageDraw.Draw(im); d.polygon([(128, 22), (226, 190), (128, 236), (30, 190)], fill=HX('#7c2f22')); flower(d, 128, 142, 52); _put('sn_po', im, (1, 1))
    im = Image.new('RGB', (128, 128), HX(G1)); d = ImageDraw.Draw(im); d.ellipse((6, 6, 122, 122), fill=HX(WH)); [d.ellipse((64 + cos(i * pi / 3) * 34 - 20, 64 + sin(i * pi / 3) * 34 - 20, 64 + cos(i * pi / 3) * 34 + 20, 64 + sin(i * pi / 3) * 34 + 20), fill=HX('#d8543c')) for i in range(6)]; d.ellipse((48, 48, 80, 80), fill=HX(YE)); _put('sn_end', im, (1, 1))
    # 2층 궁창판: 붉은 널 + 흰 태극 소용돌이
    def taeguk(d, x, y, r, bg): P = [(x + cos(a) * r, y + sin(a) * r) for a in np.linspace(.9, 2 * pi - .25, 50)]; I = [(x + r * .2 + cos(a) * r * .62 * (1 - .22 * (i / 49)), y + r * .1 + sin(a) * r * .62 * (1 - .22 * (i / 49))) for i, a in enumerate(np.linspace(2 * pi - .7, 1.2, 50))]; d.polygon(P + I, fill=HX('#eceee8')); d.ellipse((x + r * .02, y - r * .34, x + r * .62, y + r * .26), fill=HX('#eceee8')); d.ellipse((x + r * .2, y - r * .2, x + r * .46, y + r * .08), fill=HX(bg))
    im = Image.new('RGB', (256, 256), HX('#8a3224')); d = ImageDraw.Draw(im); d.rectangle((10, 10, 246, 246), fill=HX('#55201a')); taeguk(d, 128, 128, 88, '#55201a'); _put('sn_tae', im, (1, 1))
    im = Image.new('RGB', (512, 256), HX('#6d2a1f')); d = ImageDraw.Draw(im); [(d.rectangle((i * 64 + 3, 0, i * 64 + 61, 256), fill=HX(RG.choice(['#6f2b20', '#66261c', '#762f23']))), d.line((i * 64, 0, i * 64, 256), fill=HX('#2a100c'), width=4)) for i in range(8)]; _put('sn_wood', _grain(im, 4, 1, 12), (2, 1.2))
    # 철엽 문짝
    im = Image.new('RGB', (512, 1024), HX('#3a1d1a')); d = ImageDraw.Draw(im)
    for j in range(26):
        for i in range(8): x, y = i * 64, j * 40; c = RG.choice(['#4a2622', '#54302a', '#42211e']); d.rectangle((x + 2, y + 2, x + 62, y + 38), fill=HX(c)); d.line((x + 2, y + 2, x + 62, y + 2), fill=HX('#6e443b'), width=2); [d.ellipse((x + q - 4, y + 30, x + q + 4, y + 38), fill=HX('#8a6a58')) for q in (12, 32, 52)]
    _put('sn_door', _grain(im, 5, 1, 13), (1, 1))
    # 현판
    im = Image.new('RGB', (420, 840), HX('#16211f')); d = ImageDraw.Draw(im); d.rectangle((0, 0, 419, 839), fill=HX(G1)); d.rectangle((14, 14, 405, 825), fill=HX(YE)); d.rectangle((22, 22, 397, 817), fill=HX('#1e4a8a'))
    for y in range(40, 820, 52): [(d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=HX(RD_)), d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=HX(WH))) for x in (40, 380)]
    [(d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=HX(RD_)), d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=HX(WH))) for x in range(92, 380, 52) for y in (40, 800)]
    d.rectangle((62, 62, 358, 778), fill=HX('#0f1012'), outline=HX(WH), width=5); F = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc', 232, index=1); [d.text((210, 180 + i * 236), ch, font=F, fill=HX('#f4f4ee'), anchor='mm', stroke_width=5, stroke_fill=HX('#f4f4ee')) for i, ch in enumerate('崇禮門')]; _put('sn_sign', im, (1, 1), 95)
    # 홍예 천장: 검은 널 위 황룡·청룡과 오색 구름
    W_, H_2 = 1536, 1536; im = Image.new('RGB', (W_, H_2), HX('#2a2426')); d = ImageDraw.Draw(im); [(d.rectangle((i * 128, 0, i * 128 + 126, H_2), fill=HX(RG.choice(['#2c2629', '#272124', '#312a2c'])))) for i in range(12)]
    def cloud(x, y, r, c1, c2, a, s):
        for c, k in ((WH, 1.1), (c1, 1.0), (c2, .58)):
            T_ = [(x + cos(a) * t * r * 3.1 + cos(a + pi / 2) * sin(t * 4.2) * r * .6 * s, y + sin(a) * t * r * 3.1 + sin(a + pi / 2) * sin(t * 4.2) * r * .6 * s, r * k * .62 * (1 - t) ** .8) for t in np.linspace(0, 1, 46)]; [d.ellipse((p - q, v - q, p + q, v + q), fill=HX(c)) for p, v, q in T_]; [d.ellipse((x + cos(t) * r * .62 - r * .5 * k, y + sin(t) * r * .62 - r * .5 * k, x + cos(t) * r * .62 + r * .5 * k, y + sin(t) * r * .62 + r * .5 * k), fill=HX(c)) for t in (a + 2, a + 3.1, a + 4.3)]
        curl(d, x, y, r * .7, WH, max(3, int(r * .09)), a, s, 1.6)
    CL = [('#e8603a', '#b8342c'), ('#2f58b0', '#16245c'), ('#2f9a78', '#145a48'), ('#e8968a', '#b84a48')]; rr = random.Random(4); pts = []
    while len(pts) < 64:
        x, y = rr.uniform(40, W_ - 40), rr.uniform(40, H_2 - 40)
        if all(hypot(x - a, y - b_) > 165 for a, b_ in pts) or len(pts) > 52: pts.append((x, y)); cloud(x, y, rr.uniform(34, 50), *rr.choice(CL), rr.uniform(0, 6.28), rr.choice((1, -1)))
    def dragon(ctrl, c, back, belly, fin, hd):
        t = np.linspace(0, 1, len(ctrl)); tt = np.linspace(0, 1, 420); from scipy.interpolate import CubicSpline; CS = CubicSpline(t, np.array(ctrl, float)); P = CS(tt); D1 = CS(tt, 1); D1 /= np.linalg.norm(D1, axis=1)[:, None]; N_ = np.stack([-D1[:, 1], D1[:, 0]], 1); R_ = 62 * np.minimum(1, np.minimum(tt * 5 + .5, (1 - tt) * 3.2 + .1))
        for i in range(0, 420, 5): p, n, r = P[i], N_[i], R_[i]; q = p + n * (r * 1.5); u = D1[i] * r * .3; d.polygon([tuple(p + n * r * .8 - u), tuple(q + D1[i] * r * .25), tuple(p + n * r * .8 + u)], fill=HX(fin))
        for i in range(420): p, r = P[i], R_[i]; d.ellipse((p[0] - r - 4, p[1] - r - 4, p[0] + r + 4, p[1] + r + 4), fill=HX('#1a1416'))
        for i in range(420): p, r, n = P[i], R_[i], N_[i]; q = p - n * r * .3; d.ellipse((q[0] - r * .72, q[1] - r * .72, q[0] + r * .72, q[1] + r * .72), fill=HX(belly))
        for i in range(420): p, r, n = P[i], R_[i], N_[i]; q = p + n * r * .18; d.ellipse((q[0] - r * .8, q[1] - r * .8, q[0] + r * .8, q[1] + r * .8), fill=HX(c))
        for i in range(0, 420, 6):
            for j in range(-2, 4): p = P[i] + N_[i] * R_[i] * (.27 * j + (.13 if (i // 6) % 2 else 0)); s = R_[i] * .24; a = degrees(atan2(D1[i][1], D1[i][0])); d.arc((p[0] - s, p[1] - s, p[0] + s, p[1] + s), a - 90, a + 90, fill=HX(back), width=4)
        for k, sg_ in ((90, 1), (150, -1), (270, 1), (330, -1)):
            p = P[k]; n = N_[k] * sg_; a = p + n * 130 + D1[k] * 40; d.line([tuple(p), tuple(p + n * 74 - D1[k] * 26), tuple(a)], fill=HX(c), width=40, joint='curve'); [d.line([tuple(a), tuple(a + (n * cos(w) + D1[k] * sin(w)) * 62)], fill=HX('#f2f2ea'), width=11) for w in (-.9, -.3, .3, .9)]
        h = P[0]; f = -D1[0]; n = N_[0]; d.ellipse((h[0] - 84, h[1] - 84, h[0] + 84, h[1] + 84), fill=HX(fin)); d.polygon([tuple(h + f * 190 + n * 20), tuple(h + f * 60 + n * 84), tuple(h - f * 40 + n * 60), tuple(h - f * 40 - n * 50), tuple(h + f * 70 - n * 20)], fill=HX(c)); d.polygon([tuple(h + f * 160 - n * 54), tuple(h + f * 60 - n * 18), tuple(h - f * 20 - n * 70)], fill=HX(hd)); e = h + f * 50 + n * 40; d.ellipse((e[0] - 22, e[1] - 22, e[0] + 22, e[1] + 22), fill=HX('#ffffff')); d.ellipse((e[0] - 10, e[1] - 10, e[0] + 10, e[1] + 10), fill=HX('#111111'))
        [d.line([tuple(h + n * s * 30), tuple(h - f * 110 + n * s * 120), tuple(h - f * 190 + n * s * 110)], fill=HX('#f0ead8'), width=13, joint='curve') for s in (1, .35)]; [d.line([tuple(h + f * 170 + n * s * 16), tuple(h + f * 210 + n * s * 120), tuple(h + f * 130 + n * s * 210)], fill=HX('#f6f6f0'), width=7, joint='curve') for s in (1, -1)]
    dragon([(330, 420), (250, 760), (560, 940), (470, 1230), (180, 1330)], '#f0b428', '#8a4a18', '#e86a2c', '#e0502a', '#d8402c'); dragon([(1180, 1120), (1290, 800), (980, 640), (1060, 330), (1370, 210)], '#48b098', '#1a5a4c', '#e89a8c', '#b85a34', '#d8503c'); d.ellipse((700, 700, 850, 850), fill=HX('#f0886a'), outline=HX(WH), width=6); curl(d, 775, 775, 54, '#b8442c', 9); _put('sn_ceil', im, (1, 1), 90)
    _put('sn_soil', _grain(_stain(Image.new('RGB', (512, 512), HX('#cdbfa6')), .05, 21, True), 7, 1, 14), (5, 5)); im = Image.new('RGB', (512, 512), HX('#8a8478')); d = ImageDraw.Draw(im); rs = random.Random(3); [(lambda x, y, a, b_, c: d.rounded_rectangle((x, y, x + a, y + b_), 12, fill=HX(c)))(i * 86 + rs.uniform(-4, 4) + (43 if j % 2 else 0) - 43, j * 64 + 3, 80, 57, rs.choice(['#b5ae9f', '#a69f90', '#c4bdae', '#98917f'])) for j in range(8) for i in range(7)]; _put('sn_bak', _grain(im, 6, 1, 15), (3.4, 3.4))
gate_textures()
# ── 자리 ──
GC = D(1029, -511); GF_ = Fr(GC[0], GC[1], -pi / 4); GY = Y(float(outer(*GC)[0]) + .45); gp = lambda u, v, y: GF_(u, v, GY + y); HB = 8.4; HL, HD = 16.9, 6.65
def Q4(m, a, b, c, d_, uv=None, col=None): quad(m, gp(*a), gp(*b), gp(*c), gp(*d_), uv, col)
def T3(m, a, b, c, uv=((0, 0),) * 3, col=None): tri(m, gp(*a), gp(*b), gp(*c), uv, col)
def bx(m, u0, u1, v0, v1, y0, y1, col=None, f='nsewt'): box3(m, GF_, u0, u1, v0, v1, GY + y0, GY + y1, col, f)
def extr(m, pts, o, a, b, t, col=None, em=None, uv=None):  # 옆모습 pts(가로,세로)를 o에서 방향 a(가로)·y로 세우고 b쪽으로 두께 t
    o = np.array(o, float); a = np.array((a[0], a[1], 0.)); b = np.array((b[0], b[1], 0.)); P = [(o + a * p + np.array((0, 0, q)), p, q) for p, q in pts]; ar = sum(p * q2 - p2 * q for (p, q), (p2, q2) in zip(pts, pts[1:] + pts[:1]))
    if ar < 0: P = P[::-1]; pts = pts[::-1]
    E, T_ = earcut(Polygon(pts)); x0, x1 = min(p for p, q in pts), max(p for p, q in pts); y0, y1 = min(q for p, q in pts), max(q for p, q in pts); U = lambda p: ((p[0] - x0) / (x1 - x0), 1 - (p[1] - y0) / (y1 - y0)); hand = cr2(np.array((a[0], a[1])), np.array((b[0], b[1])))
    for i, j, k in T_:
        t3 = [E[i], E[j], E[k]]; s = (t3[1][0] - t3[0][0]) * (t3[2][1] - t3[0][1]) - (t3[1][1] - t3[0][1]) * (t3[2][0] - t3[0][0]); t3 = t3 if s > 0 else t3[::-1]; W0 = [o + a * p[0] + np.array((0, 0, p[1])) for p in t3]
        for sd, off in ((1, t / 2), (-1, -t / 2)):
            V_ = [tuple(w + b * off) for w in W0]; uu = [U(p) for p in t3]; fl = (sd * hand > 0) ; V_, uu = (V_, uu) if fl else (V_[::-1], uu[::-1]); T3(m, *V_, uu, col)
    for (p, _, _), (q, _, _) in zip(P, P[1:] + P[:1]):
        r = [tuple(p - b * t / 2), tuple(q - b * t / 2), tuple(q + b * t / 2), tuple(p + b * t / 2)]; Q4(em or 'paint', *(r if hand > 0 else r[::-1]), None if em is None else ((0, 1), (1, 1), (1, 0), (0, 0)), col if em is None else None)
# ── 육축 ──
DV = 0.; STAIRS = True; SLIT = False; PN = lambda L_: {4: 3, 5: 4, 8: 8, 3: 3}.get(int(round(L_)), max(2, int(L_ / 1.0)))      # 흥인지문(tools/make_heunginjimun)에서 바꿔 쓴다
def base_gate():
    bat = lambda y: .32 * (1 - y / HB); uvf = lambda u, y: ((u + 16.9) / 33.8, 1 - y / HB); AR, AJ, AH = 2.95, 2.5, 5.45      # 홍예: 반지름, 곁선대 높이, 꼭대기
    arc = [(AR * cos(t), AJ + AR * sin(t)) for t in np.linspace(pi, 0, 25)]
    for s in (1, -1):                                      # 앞(+), 뒤(-)
        V_ = lambda y: s * (HD + bat(y)); e = lambda u: u * (1 + 0)
        def q(u0, u1, a0, a1, b0, b1): P = [(s * u0, V_(a0), a0), (s * u1, V_(a1), a1), (s * u1, V_(b1), b1), (s * u0, V_(b0), b0)]; Q4('sn_base', *P, [uvf(s * s * p[0] * s, p[2]) for p in P])
        cs = np.linspace(-HL - .3, -AR, 8)
        for k in range(7): [q(cs[k], cs[k + 1], h, h, h + HB / 4, h + HB / 4) for h in np.arange(4) * HB / 4]; [q(-cs[k + 1], -cs[k], h, h, h + HB / 4, h + HB / 4) for h in np.arange(4) * HB / 4]
        q(-HL - .3, -AR, -3, -3, 0, 0); q(AR, HL + .3, -3, -3, 0, 0)
        for (x0, h0), (x1, h1) in zip(arc, arc[1:]): q(x0, x1, h0, h1, HB, HB)
        # 홍예돌 13장과 선단석 3장씩: 벽보다 조금 튀어나온다
        n = 13
        for i in range(n):
            t0, t1 = pi - pi * i / n - .006, pi - pi * (i + 1) / n + .006; R1 = AR + .98
            P = [(AR * cos(t0), AJ + AR * sin(t0)), (AR * cos((t0 + t1) / 2), AJ + AR * sin((t0 + t1) / 2)), (AR * cos(t1), AJ + AR * sin(t1)), (R1 * cos(t1), AJ + R1 * sin(t1)), (R1 * cos((t0 + t1) / 2), AJ + R1 * sin((t0 + t1) / 2)), (R1 * cos(t0), AJ + R1 * sin(t0))]; k = RG.uniform(.0, 1)
            vf = V_(3) + s * .1
            for a, b, c, d_ in ((0, 1, 4, 5), (1, 2, 3, 4)): W4 = [(s * P[j][0], vf, P[j][1]) for j in (a, b, c, d_)]; Q4('sn_arch', *W4, [(w[0] / 3 + k, w[2] / 3 + k) for w in W4])
            for a, b in ((5, 4), (4, 3)): W4 = [(s * P[a][0], vf, P[a][1]), (s * P[b][0], vf, P[b][1]), (s * P[b][0], vf - s * .25, P[b][1]), (s * P[a][0], vf - s * .25, P[a][1])]; Q4('sn_arch', *W4)
        for sd in (1, -1):
            for j in range(3): y0, y1 = j * AJ / 3 + .01, (j + 1) * AJ / 3 - .01; w = (1.3, .98, 1.15)[j]; u0, u1 = sorted((sd * AR, sd * (AR + w))); box3('sn_arch', GF_, u0, u1, *sorted((V_(1) - s * .2, V_(1) + s * .1)), GY + y0, GY + y1, None, 'nsewt')
        # 누혈(물 빠지는 돌) 4개
        for u in (-12.3, -4.3, 4.3, 12.3): bx('sn_arch', u - .22, u + .22, *sorted((s * HD, s * (HD + .75))), HB - .62, HB - .22, None, 'nsewtb')
        # 홍예 안: 앞 3.1m은 둥근 천장
        for (x0, h0), (x1, h1) in zip(arc, arc[1:]): a, b = V_(1) + s * .1, s * 3.5; W4 = [(x0, a, h0), (x1, a, h1), (x1, b, h1), (x0, b, h0)]; Q4('sn_arch', *(W4[::-1] if s > 0 else W4), [(k / 3, j / 3) for k, j in ((0, 0), (1, 0), (1, 3), (0, 3))])
        for sd in (1, -1): a, b = V_(1) + s * .1, s * 3.5; W4 = [(sd * AR, a, -.5), (sd * AR, b, -.5), (sd * AR, b, AJ), (sd * AR, a, AJ)]; Q4('sn_arch', *(W4 if sd * s < 0 else W4[::-1]))
        # 안쪽 방과 이어지는 어깨벽
        for (x0, h0), (x1, h1) in zip(arc, arc[1:]): W4 = [(x0, s * 3.5, h0), (x1, s * 3.5, h1), (x1, s * 3.5, 7.35), (x0, s * 3.5, 7.35)]; Q4('sn_side', *(W4 if s < 0 else W4[::-1]))
        for sd in (1, -1): a, b = sorted((sd * AR, sd * 3.75)); W4 = [(a, s * 3.5, -.5), (b, s * 3.5, -.5), (b, s * 3.5, 7.35), (a, s * 3.5, 7.35)]; Q4('sn_side', *(W4 if s < 0 else W4[::-1]))
    for sd in (1, -1):
        W4 = [(sd * 3.75, 3.5, -.5), (sd * 3.75, -3.5, -.5), (sd * 3.75, -3.5, 7.35), (sd * 3.75, 3.5, 7.35)]; Q4('sn_side', *(W4 if sd < 0 else W4[::-1]))
        # 철엽 문짝: 낮에는 안쪽으로 열어 둔다
        a = Fr(0, 0, 0); u0 = sd * 3.05; bx('sn_door', *sorted((u0 + sd * .5, u0 + sd * .66)), .4, 3.35, .05, 5.9, None, 'ns'); [Q4('sn_door', *(W if g else W[::-1]), ((0, 1), (1, 1), (1, 0), (0, 0))) for g, W in ((sd > 0, [(u0 + sd * .5, .4, .05), (u0 + sd * .5, 3.35, .05), (u0 + sd * .5, 3.35, 5.9), (u0 + sd * .5, .4, 5.9)]),)]; [Q4('sn_door', *(W4 if sd < 0 else W4[::-1]), ((0, 1), (1, 1), (1, 0), (0, 0))) for W4 in ([(u0 + sd * .5, .4, .05), (u0 + sd * .5, 3.35, .05), (u0 + sd * .5, 3.35, 5.9), (u0 + sd * .5, .4, 5.9)],)]
        bx('sn_side', *sorted((sd * HL, sd * (HL + .3))), -HD, HD, -3, HB, None, 'ew')
    Q4('sn_ceil', (-3.75, -3.5, 7.35), (3.75, -3.5, 7.35), (3.75, 3.5, 7.35), (-3.75, 3.5, 7.35), ((0, 0), (1, 0), (1, 1), (0, 1))); [bx('sn_wood', -3.75, 3.75, v - .16, v + .16, 7.0, 7.35, None, 'nsb') for v in (-3.3, 3.3)]
    bx('sn_bak', -AR - .8, AR + .8, -HD - 1.2, HD + 1.2, -.6, .05, None, 't'); bx('sn_bak', -HL, HL, -HD, HD, HB - .5, HB, None, 't')
    # 전돌 여장(앞뒤·양옆)과 기와 갓
    def para(u0, v0, u1, v1, h=1.5):
        d = np.array((u1 - u0, v1 - v0)); L_ = np.hypot(*d); d /= L_; n = np.array((-d[1], d[0])) * .28; f = [(u0 + n[0], v0 + n[1]), (u1 + n[0], v1 + n[1]), (u1 - n[0], v1 - n[1]), (u0 - n[0], v0 - n[1])]
        for (a, b) in zip(f, f[1:] + f[:1]): W4 = [(*b, HB), (*a, HB), (*a, HB + h), (*b, HB + h)]; Q4('sn_brick', *W4[::-1][2:] + W4[::-1][:2]); Q4('sn_brick', *W4)
        g = [(p - d * .0) for p in map(np.array, f)]; c = [(g[0] + g[3]) / 2, (g[1] + g[2]) / 2]; m = n / .28 * .42
        for s in (1, -1): a, b = c[0] + m * s, c[1] + m * s; W4 = [(*a, HB + h), (*b, HB + h), (*c[1], HB + h + .24), (*c[0], HB + h + .24)]; Q4('sn_tile', *(W4 if s > 0 else W4[::-1])); Q4('sn_tile', *(W4[::-1] if s > 0 else W4)); W4 = [(*a, HB + h - .1), (*b, HB + h - .1), (*b, HB + h + .02), (*a, HB + h + .02)]; Q4('paint', *W4, None, '#3a3c3e'); Q4('paint', *W4[::-1], None, '#3a3c3e')
    for s in (1, -1): para(-HL, s * (HD - .3), HL, s * (HD - .3))
    for s in (1, -1):
        para(s * (HL - .3), -HD + .6, s * (HL - .3), DV - 1.15); para(s * (HL - .3), DV + 1.15, s * (HL - .3), HD - .6)
        for v in (-1.3, 1.3): bx('sn_brick', *sorted((s * (HL - .85), s * HL)), DV + v - .36, DV + v + .36, HB, HB + 2.7)      # 협문
        bx('sn_wood', *sorted((s * (HL - .5), s * (HL - .36))), DV - .95, DV + .95, HB + .1, HB + 2.3); bx('sn_beam2', *sorted((s * (HL - .8), s * (HL - .05))), DV - 1.0, DV + 1.0, HB + 2.3, HB + 2.7, None, 'nsew')
        for k in (1, -1): a, b = s * (HL - .42) - 1.05, s * (HL - .42) + 1.05; c = s * (HL - .42); W4 = [(c + k * 1.0, DV - 2.1, HB + 2.7), (c + k * 1.0, DV + 2.1, HB + 2.7), (c, DV + 1.75, HB + 3.45), (c, DV - 1.75, HB + 3.45)]; W4 = W4 if k > 0 else W4[::-1]; Q4('sn_tile', *W4[::-1]); Q4('sn_tile', *W4); [bar('sn_rib', gp(c + k * 1.02, DV + v, HB + 2.76), gp(c, DV + v * .84, HB + 3.52), .13) for v in np.arange(-1.95, 2, .3)]
        bar('sn_plas', gp(c, DV - 1.85, HB + 3.55), gp(c, DV + 1.85, HB + 3.55), .3)
        # 뒤편 돌계단: 협문에서 옆면을 따라 안쪽(북동)으로 내려간다
        if not STAIRS: continue
        n = 26
        for i in range(n): y1 = HB - (i + 1) * HB / n; v1 = 1.2 - i * .46; bx('sn_cap', *sorted((s * HL, s * (HL + 2.7))), v1 - .46, v1, -2, y1 + HB / n, None, 'nt'); bx('sn_wall', *sorted((s * (HL + 2.7), s * (HL + 3.15))), v1 - .46, v1, -2, y1 + HB / n + .55, None, 'nsewt')
        bx('sn_cap', *sorted((s * HL, s * (HL + 3.15))), 1.2, 3.4, -2, HB, None, 'nsewt'); bx('sn_side', *sorted((s * HL, s * (HL + 3.15))), 3.4, 3.42, -2, HB + .9, None, 'nsewt')
# ── 지붕 ──
class Roof:
    def __init__(s, Xc, Zc, xr, zr, ye, yr, rise, bul): s.Xc, s.Zc, s.xr, s.zr, s.ye, s.yr, s.rise, s.bul = Xc, Zc, xr, zr, ye, yr, rise, bul
    def front(s, x): return s.Xc, s.Zc, s.xr, s.zr
    def ax(s, side): return (s.Xc, s.Zc, s.xr, s.zr) if side % 2 == 0 else (s.Zc, s.Xc, s.zr, s.xr)      # side 0 앞, 1 오른, 2 뒤, 3 왼
    def eave(s, side, x): A, W_, a, w = s.ax(side); c = min(1, max(0, (abs(x) - a) / (A - a))); return W_ - s.bul * (1 - c * c), c
    def h(s, side, x, t): c = s.eave(side, x)[1]; f = t * (.66 + .34 * t); return s.ye + (s.yr - s.ye) * f + s.rise * c ** 2.3 * (1 - t) ** 1.6
    def tmax(s, side, x): A, W_, a, w = s.ax(side); return 1. if abs(x) <= a else max(0, 1 - (abs(x) - a) / (A - a))
    def at(s, side, x, t, dy=0): A, W_, a, w = s.ax(side); e = s.eave(side, x)[0]; z = e + (w - e) * t; y = s.h(side, x, t) + dy; return ((x, z, y), (z, -x, y), (-x, -z, y), (-z, x, y))[side]
def tiles(R, pitch=.315):
    for sd in range(4):
        A, W_, a, w = R.ax(sd); n = int(2 * A / pitch); xs = [-A + (i + .5) * 2 * A / n for i in range(n)]; st = 2 * A / n; r = .098; prev = None
        ln = W_ - w; NS = 12
        g = [-A] + [x - st / 2 for x in xs[1:]] + [A]
        for x0, x1 in zip(g, g[1:]):                       # 암키와 바닥
            m0, m1 = R.tmax(sd, x0), R.tmax(sd, x1); k = max(2, int(NS * max(m0, m1)))
            for j in range(k): P = [R.at(sd, x0, m0 * j / k), R.at(sd, x1, m1 * j / k), R.at(sd, x1, m1 * (j + 1) / k), R.at(sd, x0, m0 * (j + 1) / k)]; Q4('sn_tile', *P, ((x0 / 1.2, -m0 * j / k * ln / 2.2), (x1 / 1.2, -m1 * j / k * ln / 2.2), (x1 / 1.2, -m1 * (j + 1) / k * ln / 2.2), (x0 / 1.2, -m0 * (j + 1) / k * ln / 2.2)))
            m = (x0 + x1) / 2; e0, e1 = R.at(sd, x0, 0), R.at(sd, x1, 0); em = R.at(sd, m, 0, -.2); ea, eb = R.at(sd, x0, 0, -.1), R.at(sd, x1, 0, -.1); T3('paint', e0, ea, em, col='#585b5e'); T3('paint', e0, em, e1, col='#505356'); T3('paint', em, eb, e1, col='#585b5e')      # 암막새
        for x in xs:                                       # 수키와
            m = R.tmax(sd, x); k = max(2, int(NS * m)); o = [(-r, .0), (-r * .72, r * .86), (0, r * 1.25), (r * .72, r * .86), (r, .0)]; L0 = [R.at(sd, x + p, 0, q) for p, q in o]
            for j in range(k):
                L1 = [R.at(sd, x + p, m * (j + 1) / k, q) for p, q in o]; u0, u1 = -m * j / k * ln / 2.9, -m * (j + 1) / k * ln / 2.9
                for i in range(4): Q4('sn_rib', L0[i], L0[i + 1], L1[i + 1], L1[i], ((i / 4, u0), (i / 4 + .25, u0), (i / 4 + .25, u1), (i / 4, u1)))
                L0 = L1
            C = R.at(sd, x, 0, .02); D_2 = [R.at(sd, x + 1.12 * r * cos(t), 0, .02 + 1.12 * r * sin(t)) for t in np.linspace(0, 2 * pi, 9)]; [T3('paint', C, D_2[i], D_2[i + 1], col='#6b6e71') for i in range(8)]
_tiles = tiles
def swept(m, pts, prof, col=None, tl=3, cap=True):         # 곡선을 따라 단면(옆,위)을 민다
    P = [np.array(p, float) for p in pts]; S_ = []; L_ = 0; U = [0]
    for i, p in enumerate(P):
        d = P[min(len(P) - 1, i + 1)] - P[max(0, i - 1)]; d /= np.linalg.norm(d); n = np.array((-d[1], d[0], 0)); n /= np.linalg.norm(n); S_.append([tuple(p + n * a + np.array((0, 0, b))) for a, b in prof]); i and U.append(U[-1] + np.linalg.norm(P[i] - P[i - 1]))
    k = len(prof)
    for i in range(len(P) - 1):
        for j in range(k): q = (j + 1) % k; Q4(m, S_[i][j], S_[i + 1][j], S_[i + 1][q], S_[i][q], ((U[i] / tl, j / k), (U[i + 1] / tl, j / k), (U[i + 1] / tl, (j + 1) / k), (U[i] / tl, (j + 1) / k)) if col is None else None, col)
    if cap: [Q4(m, *(E if f else E[::-1]), None, col) for f, E in ((1, [S_[0][j] for j in (0, 1, 2, 3)]), (0, [S_[-1][j] for j in (0, 1, 2, 3)]))]
BOX = lambda w, h: [(w / 2, -.12), (w / 2, h), (-w / 2, h), (-w / 2, -.12)]
def figure(p, a, s=1., big=False):                         # 잡상: 앉은 짐승(첫째는 삿갓 쓴 사람)
    c = gp(*p); col = '#3f4245'; d = np.array(a, float); d /= np.hypot(*d); q = lambda f, y: gp(p[0] + d[0] * f, p[1] + d[1] * f, p[2] + y)
    cyl('paint', c[0], c[2], c[1], c[1] + .3 * s, .1 * s, .065 * s, 7, col, True); e = q(.05 * s, .36 * s); cyl('paint', e[0], e[2], e[1] - .06 * s, e[1] + .07 * s, .075 * s, .05 * s, 6, col, True)
    if big: cyl('paint', e[0], e[2], e[1] + .05 * s, e[1] + .12 * s, .15 * s, .02, 8, col, True)
    else: bar('paint', q(.05 * s, .36 * s), q(.19 * s, .33 * s), .06 * s, col); bar('paint', q(-.08 * s, .08 * s), q(-.15 * s, .3 * s), .035 * s, col)
    [bar('paint', q(.08 * s, .17 * s), q(.13 * s, .0), .04 * s, col)]
def ridges(R, nfig, main):
    for sx, sz in ((1, 1), (1, -1), (-1, -1), (-1, 1)):    # 추녀마루: 흰 양성 + 기와 등
        L_ = []
        for t in np.linspace(.0, 1, 15): x = R.Xc + (R.xr - R.Xc) * t; z = R.Zc + (R.zr - R.Zc) * t; L_.append((sx * x, sz * z, R.h(0, x, t)))
        L_ = L_[0:]; g = [L_[0]] + L_[1:]; (lambda Z_: (swept('sn_plas', Z_, BOX(.44, .58)), swept('sn_rib', [(a, b, c + .58) for a, b, c in Z_], [(.27, 0), (.16, .13), (-.16, .13), (-.27, 0)], None, 2.9)))(g if sx * sz > 0 else g)
        e = np.array((sx * (R.Xc - R.xr), sz * (R.Zc - R.zr))); e /= np.hypot(*e); P = np.array([(a, b, c) for a, b, c in L_]); s_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); at = lambda d: tuple(np.array([np.interp(d, s_, P[:, k]) for k in range(3)]) + (0, 0, .7))
        for i in range(nfig): figure(at(.3 + i * .48), e, 1.05, i == 0)
        p = at(.3 + nfig * .48 + .35); extr('paint', [(-.55, 0), (.42, 0), (.5, .2), (.34, .3), (.5, .46), (.28, .52), (.12, .82), (-.06, .6), (-.3, .66), (-.55, .4)], (p[0], p[1], p[2] - .04), e, (-e[1], e[0]), .3, '#414447')      # 용두
        t = (sx * (R.Xc + .12), sz * (R.Zc + .12), R.h(0, R.Xc, 0) - .34); extr('paint', [(-.5, -.18), (.2, -.16), (.34, .0), (.16, .06), (.3, .2), (.0, .24), (-.5, .2)], t, e, (-e[1], e[0]), .34, '#45484b')      # 토수
    if main:
        L_ = [(x, 0, R.yr + .55 * (abs(x) / R.xr) ** 2.1) for x in np.linspace(-R.xr - .1, R.xr + .1, 23)]; swept('sn_plas', L_, [(.27, -.5), (.25, .95), (-.25, .95), (-.27, -.5)]); swept('sn_rib', [(a, b, c + .95) for a, b, c in L_], [(.36, 0), (.2, .17), (-.2, .17), (-.36, 0)], None, 2.9)
        for s in (1, -1): extr('paint', [(-.72, 0), (.42, 0), (.5, .5), (.46, 1.0), (.62, 1.34), (.3, 1.62), (-.02, 1.5), (.08, 1.2), (-.16, 1.12), (-.3, 1.3), (-.52, 1.12), (-.46, .86), (-.86, .74), (-.66, .58), (-.92, .44), (-.62, .32)], (s * (R.xr - .1), 0, L_[-1][2] + .78), (s, 0), (0, 1), .42, '#3d4043'); bx('paint', *sorted((s * (R.xr - .75), s * (R.xr + .35))), -.3, .3, L_[-1][2] + .6, L_[-1][2] + .84, '#3d4043')      # 취두
    else:
        for sd in range(4): A, W_, a, w = R.ax(sd); swept('sn_plas', [R.at(sd, x, 1) for x in np.linspace(-a, a, 5)], BOX(.34, .34)); swept('sn_rib', [R.at(sd, x, 1, .34) for x in np.linspace(-a, a, 5)], [(.2, 0), (.12, .1), (-.12, .1), (-.2, 0)], None, 2.9)
def eaves(R, cx, cz, yin):                                 # 서까래(둥근) + 부연(네모) + 개판. 모서리는 부챗살
    for sd in range(4):
        A, W_, a, w = R.ax(sd); ca, cw = (cx, cz) if sd % 2 == 0 else (cz, cx); tr = lambda x, z, y: ((x, z, y), (z, -x, y), (-x, -z, y), (-z, x, y))[sd]; n = int(2 * A / .36); last = None
        for i in range(n + 1):
            x = -A + .1 + (2 * A - .2) * i / n; e = R.eave(sd, x)[0]; yo = R.h(sd, x, 0) - .26; xi = max(-ca + .25, min(ca - .25, x)) if abs(x) < ca else (1 if x > 0 else -1) * (ca - .25 + .0 * x); I = (xi, cw - .1, yin); O = (x, e - .12, yo)
            M_ = tuple(np.array(I) + (np.array(O) - I) * .76); M1 = (M_[0], M_[1], M_[2] - .12); bar('paint', gp(*tr(*I)), gp(*tr(*M1)), .17, '#235c48'); ang = np.array(O) - np.array(M_)
            s0 = tuple(np.array(I) + (np.array(O) - I) * .62); bar('paint', gp(*tr(s0[0], s0[1], s0[2] + .1)), gp(*tr(*O)), .125, '#2a6a52')
            for C, r in ((M1, .105), (O, .085)):               # 마구리 꽃
                c = tr(C[0], C[1] + .03, C[2]); t = tr(1, 0, 0); H = [(-r, -r), (r, -r), (r, r), (-r, r)]; Q4('sn_end', *[(c[0] + t[0] * p, c[1] + t[1] * p, c[2] + q) for p, q in H], ((0, 1), (1, 1), (1, 0), (0, 0)))
            cur = (I, M_, O)
            if last: 
                for p, q in ((0, 1), (1, 2)): W4 = [tr(*last[p][:2], last[p][2] + .1), tr(*cur[p][:2], cur[p][2] + .1), tr(*cur[q][:2], cur[q][2] + .12), tr(*last[q][:2], last[q][2] + .12)]; Q4('paint', *W4[::-1], None, '#173a31'); Q4('paint', *W4, None, '#173a31')
                W4 = [tr(last[2][0], last[2][1] + .1, last[2][2] + .06), tr(cur[2][0], cur[2][1] + .1, cur[2][2] + .06), tr(cur[2][0], cur[2][1] + .1, cur[2][2] + .2), tr(last[2][0], last[2][1] + .1, last[2][2] + .2)]; Q4('paint', *W4, None, '#a8402c')      # 평고대(붉은 띠)
            last = cur
    for sx in (1, -1):
        for sz in (1, -1): bar('paint', gp(sx * (cx - .4), sz * (cz - .4), yin - .1), gp(sx * R.Xc, sz * R.Zc, R.h(0, R.Xc, 0) - .42), .34, '#a8402c'); bar('paint', gp(sx * (cx - .4), sz * (cz - .4), yin - .32), gp(sx * (R.Xc - 1.6), sz * (R.Zc - 1.6), R.h(0, R.Xc, 0) - .95), .3, '#235c48')      # 추녀·사래
# ── 공포(다포): 출목마다 첨차·소로, 살미 끝은 앙서 ──
CH = lambda L_: [(-L_ / 2, .23), (-L_ / 2, .1), (-L_ / 2 + .12, .03), (-L_ / 2 + .26, 0), (L_ / 2 - .26, 0), (L_ / 2 - .12, .03), (L_ / 2, .1), (L_ / 2, .23)]
def gongpo(p, a, b, y, tiers, H, col=True):                # p=(u,v) 기둥선, a=벽 방향, b=바깥
    a = np.array(a, float); b = np.array(b, float); p = np.array(p, float); st = H / (tiers + 1); o = lambda k: p + b * k
    e = lambda c, w, y0, y1, m='sn_soro', f=None: (lambda C: [Q4(m, *W4, ((0, 1), (1, 1), (1, 0), (0, 0))) for W4 in C])((lambda x0, x1, z0, z1: [[(*(c + a * x0 + b * z1), y0), (*(c + a * x1 + b * z1), y0), (*(c + a * x1 + b * z1), y1), (*(c + a * x0 + b * z1), y1)][::1 if cr2(a, b) > 0 else -1], [(*(c + a * x1 + b * z1), y0), (*(c + a * x1 + b * z0), y0), (*(c + a * x1 + b * z0), y1), (*(c + a * x1 + b * z1), y1)][::1 if cr2(a, b) > 0 else -1], [(*(c + a * x0 + b * z0), y0), (*(c + a * x0 + b * z1), y0), (*(c + a * x0 + b * z1), y1), (*(c + a * x0 + b * z0), y1)][::1 if cr2(a, b) > 0 else -1], [(*(c + a * x0 + b * z0), y0), (*(c + a * x1 + b * z0), y0), (*(c + a * x1 + b * z1), y0), (*(c + a * x0 + b * z1), y0)][::1 if cr2(a, b) < 0 else -1]])(-w / 2, w / 2, -w / 2, w / 2))
    e(p, .46, y, y + st * .8)                              # 주두
    for k in range(1, tiers + 1):
        yy = y + st * (k - .2)
        for j in range(0, k + 1): L_ = 1.36 if (k + j) % 2 and j < tiers else 1.0; c = o(j * .44); extr('sn_cheom', CH(L_), (*c, yy), a, b, .13, '#1f5a47'); [e(c + a * s * (L_ / 2 - .12), .2, yy + .23, yy + st) for s in (1, -1)]; e(c, .2, yy + .23, yy + st)
        z = k * .44; extr('sn_cheom', [(-.5, 0), (z + .1, 0), (z + .34, -.02), (z + .62, .2), (z + .66, .3), (z + .36, .2), (z + .1, .24), (-.5, .24)], (*p, yy), b, a, .15, '#a8402c')      # 살미(앙서)
def perim(cx, cz, ax_, az):                                # 둘레 칸: (시작, 끝, 벽방향, 바깥)
    O_ = []
    for s in (1, -1): X_ = ax_ if s > 0 else [-x for x in ax_]; O_ += [((X_[i], s * cz), (X_[i + 1], s * cz), (s, 0), (0, s)) for i in range(len(X_) - 1)]
    for s in (1, -1): Z_ = [-z for z in az] if s > 0 else az; O_ += [((s * cx, Z_[i]), (s * cx, Z_[i + 1]), (0, -s if Z_[0] > Z_[1] else s), (s, 0)) for i in range(len(Z_) - 1)]
    return O_
def storey(cx, cz, ax_, az, y0, ycol, hb, tiers, hg, step, lower):
    cols = [(x, z) for x in ax_ for z in az if abs(x) > cx - .01 or abs(z) > cz - .01]
    for x, z in cols + [(x, 0) for x in ax_[1:-1]]: c = gp(x, z, 0); cyl('sn_cap', c[0], c[2], GY + y0 - .3, GY + y0 + .12, .42, .36, 14); cyl('paint', c[0], c[2], GY + y0 + .1, GY + ycol + hb, .27, .25, 16, '#9c3b28', False)
    for A_, B_, a, b in perim(cx, cz, ax_, az):
        A_, B_, a, b = (np.array(v, float) for v in (A_, B_, a, b)); L_ = np.hypot(*(B_ - A_)); a = (B_ - A_) / L_; fl = cr2(a, b) > 0
        def slab(m, s0, s1, z0, z1, ya, yb, uv=None, col=None, top=True):
            P = lambda s, z, y: (*(A_ + a * s + b * z), y)
            for W4 in ([P(s0, z1, ya), P(s1, z1, ya), P(s1, z1, yb), P(s0, z1, yb)], [P(s1, z0, ya), P(s0, z0, ya), P(s0, z0, yb), P(s1, z0, yb)]): Q4(m, *(W4 if fl else [W4[1], W4[0], W4[3], W4[2]]), uv, col)
            for W4 in ([P(s0, z1, yb), P(s1, z1, yb), P(s1, z0, yb), P(s0, z0, yb)], [P(s0, z0, ya), P(s1, z0, ya), P(s1, z1, ya), P(s0, z1, ya)]): Q4('paint', *(W4 if fl else W4[::-1]), None, '#1f5a47')
        F = ((0, 1), (1, 1), (1, 0), (0, 0)); bm = 'sn_beam' if L_ > 6 else 'sn_beam2'
        slab(bm, .24, L_ - .24, -.14, .14, ycol, ycol + hb, F); slab('sn_pyung', -.1, L_ + .1, -.26, .26, ycol + hb, ycol + hb + .24)
        if lower: slab(bm, .24, L_ - .24, -.1, .1, ycol - .62, ycol - .22, F); [slab('sn_soro', s - .09, s + .09, -.07, .07, ycol - .22, ycol, F) for s in np.linspace(.9, L_ - .9, max(2, int(L_ / 1.1)))]; slab('paint', .2, L_ - .2, -.1, .1, y0 + .1, y0 + .4, None, '#9c3b28')
        else:
            n = PN(L_); h1 = y0 + 1.0; w = (L_ - .5) / n; slab('sn_wood', .2, L_ - .2, -.06, .06, h1 + .1, ycol); slab('paint', .2, L_ - .2, -.12, .14, h1, h1 + .14, None, '#a8402c'); slab('paint', .2, L_ - .2, -.12, .14, y0, y0 + .14, None, '#a8402c')
            for i in range(n): slab('sn_tae', .25 + i * w + .03, .25 + (i + 1) * w - .03, -.05, .09, y0 + .14, h1, F)
            for i in range(1, n): slab('paint', .25 + i * w - .04, .25 + i * w + .04, -.06, .1, h1 + .14, ycol, None, '#8a3424')
        yg = ycol + hb + .24; n = max(1, round(L_ / step)); [gongpo(A_ + a * L_ * i / n, a, b, yg, tiers, hg) for i in range(0, n)]
        for i in range(n): slab('sn_po', L_ * i / n + .24, L_ * (i + 1) / n - .24, -.05, .02, yg, yg + hg, F)
        slab('paint', -.2, L_ + .2, -.12, .12, yg + hg - .02, yg + hg + .28, None, '#235c48'); slab('sn_pyung', -.44 * tiers, L_ + .44 * tiers, .44 * tiers - .12, .44 * tiers + .12, yg + hg - .02, yg + hg + .24)
    for sx in (1, -1):
        for sz in (1, -1): r = np.array((sx, sz)) / 2 ** .5; gongpo((sx * cx, sz * cz), (-r[1], r[0]), r, ycol + hb + .24, tiers + 1, hg)
def pavilion():
    y0 = HB + .32; bx('sn_cap', -14.2, 14.2, -5.3, 5.3, HB - .1, y0); A1 = [-13.35, -8.75, -4.15, 4.15, 8.75, 13.35]; Z1 = [-4.45, 0, 4.45]; bx('sn_wood', -13.3, 13.3, -4.4, 4.4, y0, y0 + .12, None, 't')
    storey(13.35, 4.45, A1, Z1, y0, HB + 2.75, .5, 2, 1.25, 1.55, True); R1 = Roof(17.7, 8.75, 12.35, 3.55, HB + 4.75, HB + 7.15, 1.75, .45); tiles(R1); ridges(R1, 7, False); eaves(R1, 13.35, 4.45, HB + 5.1)
    bx('sn_wood', -13.0, 13.0, -4.2, 4.2, HB + 4.6, HB + 4.7, None, 'tb'); [bx('sn_beam', x - .18, x + .18, -4.4, 4.4, HB + 3.3, HB + 3.8, None, 'ewb') for x in A1[1:-1]]
    A2 = [-12.0, -8.2, -4.05, 4.05, 8.2, 12.0]; Z2 = [-3.2, 0, 3.2]; y2 = HB + 7.0; storey(12.0, 3.2, A2, Z2, y2, HB + 8.75, .5, 3, 1.5, 1.45, False); R2 = Roof(17.0, 8.1, 8.9, 0., HB + 10.75, HB + 14.1, 2.0, .5); tiles(R2); ridges(R2, 9, True); eaves(R2, 12.0, 3.2, HB + 11.15); bx('sn_wood', -12, 12, -3.2, 3.2, HB + 10.9, HB + 11, None, 'tb')
    # 현판: 처마 밑에 앞으로 기울여 단다
    w, h = .72, 2.55; a0, a1 = (5.1, HB + 8.75), (5.75, HB + 8.75 + h); P = [(-w, a0[0], a0[1]), (w, a0[0], a0[1]), (w, a1[0], a1[1]), (-w, a1[0], a1[1])]; Q4('sn_sign', *P, ((0, 1), (1, 1), (1, 0), (0, 0))); B2 = [(x, v - .16, y) for x, v, y in P]; Q4('paint', *B2[::-1], None, '#1f5a47'); [Q4('paint', B2[i], B2[(i + 1) % 4], P[(i + 1) % 4], P[i], None, '#1f5a47') for i in range(4)]
# ── 좌우 성벽: 점마다 (바깥선 u,v) 높이. 안쪽은 흙비탈 ──
def merlon(a, b, y0, y1, n_, h=1.05, t=.75, m='sn_wall'):  # 여장 한 타: 몸돌 + 옥개석 + 총안 3개
    a, b = np.array(a), np.array(b); d = (b - a); L_ = np.hypot(*d); d /= L_; n_ = np.array(n_); fl = cr2(d, n_) > 0; P = lambda s, z, y: (*(a + d * s + n_ * z), y); q = lambda m_, W4, uv=None, c=None: Q4(m_, *(W4 if fl else W4[::-1]), uv, c); g = .07; Y_ = lambda s: y0 + (y1 - y0) * s / L_
    q(m, [P(g, 0, Y_(g) - .1), P(L_ - g, 0, Y_(L_) - .1), P(L_ - g, 0, Y_(L_) + h), P(g, 0, Y_(g) + h)]); q(m, [P(L_ - g, -t, Y_(L_) - .1), P(g, -t, Y_(0) - .1), P(g, -t, Y_(0) + h), P(L_ - g, -t, Y_(L_) + h)]); q(m, [P(L_ - g, 0, Y_(L_) - .1), P(L_ - g, -t, Y_(L_) - .1), P(L_ - g, -t, Y_(L_) + h), P(L_ - g, 0, Y_(L_) + h)]); q(m, [P(g, -t, Y_(0) - .1), P(g, 0, Y_(0) - .1), P(g, 0, Y_(0) + h), P(g, -t, Y_(0) + h)])
    c = h + .22; z0, z1 = .1, -t - .1; zm = -t / 2
    for za, zb, s in ((z0, zm, 1), (zm, z1, 1)): ya, yb = (h, h + .2) if za == z0 else (h + .2, h); q('sn_cap', [P(0.02, za, Y_(0) + ya), P(L_ - .02, za, Y_(L_) + ya), P(L_ - .02, zb, Y_(L_) + yb), P(.02, zb, Y_(0) + yb)])
    for z, s in ((z0, 1), (z1, -1)): W4 = [P(.02, z, Y_(0) + h - .14), P(L_ - .02, z, Y_(L_) + h - .14), P(L_ - .02, z, Y_(L_) + h + .01), P(.02, z, Y_(0) + h + .01)]; q('sn_cap', W4 if s > 0 else [W4[1], W4[0], W4[3], W4[2]])
    for s in (L_ * .2, L_ * .5, L_ * .8):
        g0, g1 = (.1, .8) if SLIT and abs(s - L_ * .5) < .01 else (.38, .68)
        for z, k in ((.012, 1), (-t - .012, -1)): W4 = [P(s - .13, z, Y_(s) + g0), P(s + .13, z, Y_(s) + g0), P(s + .13, z, Y_(s) + g1), P(s - .13, z, Y_(s) + g1)]; q('paint', W4 if k > 0 else [W4[1], W4[0], W4[3], W4[2]], None, '#1d1c1a')
def citywall(path, n_sign, thick, hs, mixlen, end):        # path: 바깥선 점들(육축에서 먼 쪽으로), hs(s)=위 높이, 끝은 계단처럼 잘린 단면
    L_ = LineString(path); T = L_.length; st = [i * T / max(1, round(T / 3.05)) for i in range(round(T / 3.05) + 1)]; at = lambda s: np.array(L_.interpolate(s).coords[0])
    def nrm(s): a, b = at(max(0, s - .5)), at(min(T, s + .5)); d = (b - a) / np.hypot(*(b - a)); return np.array((-d[1], d[0])) * n_sign
    G0 = lambda p: (lambda c: float(outer(c[0] * S + OX, c[2] * S + OZ)[0]) / S + .2 - GY)(gp(p[0], p[1], 0))
    for s0, s1 in zip(st, st[1:]):
        a, b = at(s0), at(s1); n0, n1 = nrm(s0), nrm(s1); h0, h1 = hs(s0), hs(s1); m = 'sn_mix' if s0 < mixlen else 'sn_wall'; fl = cr2(b - a, n0) > 0; bt = .07
        for k in range(4):                                 # 조금씩 들여쌓기
            z0, z1 = (4 - k) * bt * 2.2, (3 - k) * bt * 2.2; lo = -2.5 if k == 0 else 0; ya0, ya1 = [(lo if k == 0 else h * k / 4) for h in (h0, h1)]; yb0, yb1 = h0 * (k + 1) / 4, h1 * (k + 1) / 4
            W4 = [(*(a + n0 * z0), ya0), (*(b + n1 * z0), ya1), (*(b + n1 * z1), yb1), (*(a + n0 * z1), yb0)]; uv = [(s / 17, -y / 8.5) for s, y in ((s0, ya0), (s1, ya1), (s1, yb1), (s0, yb0))]; Q4(m, *(W4 if fl else W4[::-1]), uv if fl else uv[::-1])
        merlon(a, b, h0, h1, n0, m=m); t0, t1 = thick(s0), thick(s1); w = 2.6
        W4 = [(*(a - n0 * .7), h0), (*(b - n1 * .7), h1), (*(b - n1 * (.7 + w)), h1), (*(a - n0 * (.7 + w)), h0)]; Q4('sn_cap', *(W4 if fl else W4[::-1]))
        for i in range(5):                                 # 안쪽 잔디 비탈
            f0, f1 = i / 5, (i + 1) / 5; pt = lambda p, n, t, h, f: (*(p - n * (.7 + w + (t - .7 - w) * f)), h + (G0(p - n * t) - h) * (f ** .85)); W4 = [pt(a, n0, t0, h0, f0), pt(b, n1, t1, h1, f0), pt(b, n1, t1, h1, f1), pt(a, n0, t0, h0, f1)]; Q4('lawn', *(W4 if fl else W4[::-1]))
    # 잘린 끝: 돌단 3층 + 단마다 잔디
    p, n = at(T), nrm(T); d = at(T) - at(T - 1); h = hs(T); fl = cr2(d, n) > 0; t = thick(T)
    for k in range(4):
        e0 = k * end / 4; hh = h * (4 - k) / 4 + (.9 if k == 0 else 0); z1 = .45 + k * .08; P = lambda e, z, y: (*(p + d * e + n * z), y)
        for W4 in ([P(e0, -t, -2.5), P(e0 + end / 4, -t, -2.5), P(e0 + end / 4, -t, hh), P(e0, -t, hh)][::-1], [P(e0, z1, -2.5), P(e0 + end / 4, z1, -2.5), P(e0 + end / 4, z1, hh), P(e0, z1, hh)], [P(e0 + end / 4, z1, -2.5), P(e0 + end / 4, -t, -2.5), P(e0 + end / 4, -t, hh), P(e0 + end / 4, z1, hh)]): Q4('sn_wall', *(W4 if fl else W4[::-1]))
        W4 = [P(e0, z1, hh), P(e0 + end / 4, z1, hh), P(e0 + end / 4, -t, hh), P(e0, -t, hh)]; Q4('lawn' if k else 'sn_cap', *(W4 if fl else W4[::-1]))
def uvk(x, y): f = lambda u: u; d = np.array(D(x, y)) - GC; c = GF_.c; s_ = GF_.s; return float((d[0] * c - d[1] * s_) / S), float((d[0] * s_ + d[1] * c) / S)
def km(px, py): return 820 + px / 4 + 77, -720 + py / 4 + 5      # 지도에서 잰 자리(4배로 본 그림 px) → 게임 자리
def draw_gate():
    base_gate(); pavilion(); E0 = (HL + .2, HD - .1); E1 = uvk(*km(600, 1250)); W0 = (-HL - .2, HD - .1); W1 = uvk(*km(338, 778))
    mid = (E0[0] + 3.2, E0[1] + 1.3); citywall([E0, mid, tuple(np.array(mid) + (np.array(E1) - mid) * .5 + (.5, .3)), E1], 1, lambda s: 12.5 - 7 * min(1, s / 48), lambda s: HB + .1 + 1.3 * (s / 50) ** 1.5, 6.2, 4.4)
    citywall([W0, tuple((np.array(W0) + W1) / 2 + (-.3, .4)), W1], -1, lambda s: 11 - 7 * min(1, s / 15), lambda s: HB - .2 - .7 * s / 15, 99, 3.2)
    # 마당: 안내판, 조명, 낮은 울타리, 관목 띠, 꽃밭
    at = lambda px, py: D(*km(px, py))
    for q in ((520, 950), (455, 985)): p = at(*q); f = Fr(p[0], p[1], .4); y = YG(*p); box3('paint', f, -.45, .45, -.45, .45, y - .1, y + .95, '#4b4742')
    for a, b in (((400, 1045), (520, 1030)), ((560, 1090), (585, 1200)), ((345, 900), (375, 945)), ((250, 1085), (330, 1068))):
        L_ = LineString([at(*a), at(*b)]); [bush(*L_.interpolate(t).coords[0], RG.uniform(.55, .7), '#3f5a2c') for t in np.arange(0, L_.length, 1.1)]; M_ = L_.parallel_offset(1.1, 'left'); [bush(*M_.interpolate(t).coords[0], RG.uniform(.5, .66), '#4a6632') for t in np.arange(1, M_.length, 1.1)]
    for i in range(46): p = at(RG.uniform(250, 318), RG.uniform(985, 1050)); y = YG(*p); cyl('leaf', X(p[0]), Z(p[1]), y, y + RG.uniform(.5, 1.0), .09, .02, 4, RG.choice(['#8fb04a', '#b9c46a', '#c9a0c0', '#dcb8d4']), False)
    for a, b in (((232, 1115), (262, 880)), ((262, 880), (330, 800)), ((150, 1340), (232, 1115)), ((712, 1330), (742, 760)), ((742, 760), (690, 650))): rails([at(*a), at(*b)], hs=(.25, .5, .75), step=2.2, col='#3f4244', pcol='#3a3c3e', h=.85, r=.04)
    for q in ((300, 1130), (450, 1290), (560, 1000), (250, 900), (690, 820), (560, 640)): lamp(*at(*q))
    trees([km(*q) for q in ((265, 1180), (300, 1250), (250, 1290), (330, 1285), (395, 1310), (455, 1290), (520, 1260), (180, 1330), (210, 1240), (680, 1290), (690, 1180), (700, 1060), (560, 1400), (640, 1390), (430, 1420))], ('pine',), 1.25)
    for (a, b, c, d_), k in (((285, 1296, 395, 1332), 1),):      # 관리동·안내소
        p = at((a + c) / 2, (b + d_) / 2); f = Fr(p[0], p[1], -.43); y = YG(*p); l, w = (9, 3.2) if k == 1 else (5.5, 4.2); box3('sn_wood', f, -l, l, -w, w, y - 1, y + 3.1); [box3('f_lob', f, -l + 1 + i * 3, -l + 3.4 + i * 3, w, w + .05, y + .2, y + 2.7, None, 's') for i in range(int(2 * l / 3))]; box3('paint', f, -l - .9, l + .9, -w - .9, w + .9, y + 3.1, y + 3.4, '#4a4d50', 'nsewtb')
if LITE: gongpo = lambda *a, **k: None; eaves = lambda *a, **k: None; figure = lambda *a, **k: None; tiles = lambda R, pitch=0: _tiles(R, 1.4)

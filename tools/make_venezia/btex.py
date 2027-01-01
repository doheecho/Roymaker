# 무늬와 간판 그림. tex() → {이름: (PIL 그림, (가로 m, 세로 m), 투명 방식)}. 간판은 글자만 있고 상표 도안은 없다(편집기로 넣는다)
import numpy as np, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
BK, BD, MD = [f'/usr/share/fonts/opentype/noto/NotoSansCJK-{w}.ttc' for w in ('Black', 'Bold', 'Medium')]; SE = '/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
font = lambda p, s: ImageFont.truetype(p, max(6, int(s)), index=1)
R = np.random.default_rng(4)
def noise(w, h, c, a=8, b=5):
    n = R.normal(0, a, (h, w, 1)) + np.asarray(Image.fromarray((R.random((max(2, h // 32), max(2, w // 32))) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), float)[..., None] / 255 * b * 2 - b; return Image.fromarray(np.clip(np.array(c, float) + n, 0, 255).astype(np.uint8))
def grid(im, dx, dy, c, w=1, off=False):
    d = ImageDraw.Draw(im); W, H = im.size
    for j, y in enumerate(np.arange(0, H, dy)):
        d.line([(0, y), (W, y)], fill=c, width=w)
        for x in np.arange((dx / 2 if off and j % 2 else 0), W, dx): d.line([(x, y), (x, y + dy)], fill=c, width=w)
    return im
PG, PGD, WT, MT = (203, 158, 141), (158, 112, 98), (232, 229, 222), (176, 181, 184)
def stone(w, h, c, ppm, band=None):                     # 화강석 판(0.9×0.6m), 밝은 가로띠
    im = noise(w, h, c, 9, 6)
    if band:
        a = np.array(im).astype(float)
        for y0, y1 in band: a[int(y0 * ppm):int(y1 * ppm)] = a[int(y0 * ppm):int(y1 * ppm)] * .45 + np.array((226, 206, 192)) * .55
        im = Image.fromarray(a.astype(np.uint8))
    return grid(im, 1.2 * ppm, .6 * ppm, tuple(int(v * .8) for v in c), 1, False)
def glass(d, x0, y0, x1, y1, nx, ny, fr=(214, 217, 218), t=3, c=None):      # 유리: 하늘이 비친 칸
    for i in range(nx):
        for j in range(ny):
            a, b = x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny; e, f = x0 + (x1 - x0) * (i + 1) / nx, y0 + (y1 - y0) * (j + 1) / ny; q = c or random.choice([(96, 128, 156), (112, 146, 172), (84, 112, 138), (128, 158, 180)]); d.rectangle([a, b, e, f], fill=q); d.polygon([(a, f), (a + (e - a) * .5, b), (a + (e - a) * .8, b), (a + (e - a) * .3, f)], fill=tuple(min(255, v + 16) for v in q)); d.rectangle([a, b, e, f], outline=fr, width=t)
def louv(d, x0, y0, x1, y1, s=7, a=(196, 199, 200), b=(104, 108, 112)):
    d.rectangle([x0, y0, x1, y1], fill=b)
    for y in np.arange(y0, y1, s): d.rectangle([x0, y, x1, min(y1, y + s * .5)], fill=a)
def tex():
    random.seed(3); T = {}; P = 48
    T['pg'] = (stone(346, 346, PG, P, [(1.8, 2.1)]), (7.2, 7.2), 0); T['pgd'] = (stone(346, 346, PGD, P, [(1.2, 1.5), (4.8, 5.1)]), (7.2, 7.2), 0); T['pgc'] = (stone(230, 346, (176, 128, 112), P, [(.6, .9), (3.0, 3.3), (5.4, 5.7)]), (4.8, 7.2), 0)
    T['wt'] = (grid(noise(288, 288, WT, 4, 3), 28.8, 28.8, (206, 203, 197)), (6, 6), 0)
    W, H = 768, 1075; u = W / 12; Hm = H / 16.8          # 상가 위층 앞면(12 × 16.8m, 1층 위)
    def base(c): return grid(noise(W, H, c, 4, 3), .9 * u, .6 * Hm, tuple(int(v * .87) for v in c))
    y = lambda m: H - m * Hm                             # 아래에서 잰 m → px
    im = base(WT); im.paste(stone(W, int(4.4 * Hm) + 1, PG, u, [(1.6, 2.1), (3.2, 3.7)]), (0, int(y(4.4)))); d = ImageDraw.Draw(im); louv(d, 1.2 * u, y(3.6), 5.2 * u, y(1.5)); d.rectangle([7 * u, y(3.7), 8.3 * u, y(.9)], fill=(92, 118, 140), outline=(206, 208, 206), width=4)
    for b_ in (5.0, 7.4, 9.8): glass(d, 0, y(b_ + 1.35), W, y(b_), 10, 1); louv(d, 0, y(b_ + 2.25), W, y(b_ + 1.4), 8)
    for i in range(6): glass(d, (.5 + 2 * i) * u, y(14.6), (1.4 + 2 * i) * u, y(13.4), 1, 1)
    d.rectangle([0, y(4.55), W, y(4.3)], fill=(112, 84, 74)); T['fS'] = (im, (12, 16.8), 0)
    im = stone(W, H, PG, u, [(3.2, 3.5), (7.4, 7.7), (11.6, 11.9)]); d = ImageDraw.Draw(im)      # 북쪽 분홍 벽: 사선 무늬 네모창
    for j in range(5):
        for i in range(5):
            a, b_ = (.5 + 2.4 * i) * u, y(2.6 + 3.1 * j); glass(d, a, b_ - 1.5 * Hm, a + 1.5 * u, b_, 2, 2, (196, 172, 160), 3); d.line([(a, b_), (a + 1.5 * u, b_ - 1.5 * Hm)], fill=(222, 198, 186), width=5)
    T['fP'] = (im, (12, 16.8), 0)
    im = base(WT); d = ImageDraw.Draw(im)                 # 북쪽 유리·루버 띠
    for j in range(5): glass(d, 0, y(1.9 + 3.3 * j), W, y(.2 + 3.3 * j), 10, 1); louv(d, 0, y(3.2 + 3.3 * j), W, y(2.0 + 3.3 * j), 8)
    T['fG'] = (im, (12, 16.8), 0)
    im = grid(noise(W, H, MT, 3, 4), 1.5 * u, 1.2 * Hm, (150, 156, 160), 2); d = ImageDraw.Draw(im); a, b_, c, e = 2 * u, y(13.4), 10 * u, y(3.4); d.rectangle([a, b_, c, e], fill=(150, 157, 161), outline=(214, 218, 220), width=9)      # 금속판 + 마름모 격자 액자
    for i in range(-8, 9):
        for s in (1, -1):
            p = [(a + (c - a) * t, b_ + (e - b_) * (.5 + i / 8 + s * (t - .5) * 1.0)) for t in np.linspace(0, 1, 60)]; p = [q for q in p if b_ <= q[1] <= e]; len(p) > 1 and d.line(p, fill=(216, 221, 223), width=5)
    T['fM'] = (im, (12, 16.8), 0)
    im = base(WT); d = ImageDraw.Draw(im)                 # 북쪽 흰 타일 + 은색 상자
    for j, b_ in enumerate((1.2, 6.0)): d.rectangle([1.4 * u, y(b_ + 3.5), 10.6 * u, y(b_)], fill=(188, 193, 196), outline=(146, 152, 156), width=5); glass(d, 1.8 * u, y(b_ + 1.9), 10.2 * u, y(b_ + .4), 8, 1); louv(d, 1.8 * u, y(b_ + 3.1), 10.2 * u, y(b_ + 2.1), 8)
    for i in range(3): glass(d, (1.6 + 3.6 * i) * u, y(15), (3.2 + 3.6 * i) * u, y(11.2), 2, 3)
    T['fW'] = (im, (12, 16.8), 0)
    im = stone(W, H, PG, u, [(1, 1.3), (5.2, 5.5), (12.8, 13.1)]); d = ImageDraw.Draw(im)      # 동쪽(난계로): 높은 유리창과 작은 네모창 줄
    for i in range(2): glass(d, (.9 + 6 * i) * u, y(4.6), (5.1 + 6 * i) * u, y(.9), 4, 3); glass(d, (.9 + 6 * i) * u, y(10.8), (5.1 + 6 * i) * u, y(6.2), 4, 4)
    for i in range(6): glass(d, (.5 + 2 * i) * u, y(14.8), (1.4 + 2 * i) * u, y(13.3), 1, 1)
    T['fE'] = (im, (12, 16.8), 0)
    im = base(WT); d = ImageDraw.Draw(im); glass(d, 0, y(3.6), W, y(.2), 8, 2)      # 모서리 원통
    for b_ in (3.8, 6.9, 10.0): louv(d, 0, y(b_ + 1.9), W, y(b_), 9); glass(d, 0, y(b_ + 3.0), W, y(b_ + 2.0), 8, 1)
    d.rectangle([0, y(16.8), W, y(13.2)], fill=(226, 228, 228)); d.line([(0, y(13.3)), (W, y(13.3))], fill=(150, 155, 158), width=6); T['fC'] = (im, (12, 16.8), 0)
    im = Image.new('RGB', (512, 340), (52, 58, 62)); d = ImageDraw.Draw(im); glass(d, 0, 0, 512, 84, 4, 1, (150, 152, 150), 6, (70, 84, 94)); glass(d, 0, 84, 512, 340, 4, 1, (150, 152, 150), 6, (88, 104, 112))      # 가게 유리
    for i in range(4): d.rectangle([i * 128 + 16, 190, i * 128 + 112, 300], fill=random.choice([(150, 132, 104), (120, 126, 118), (146, 120, 96), (104, 116, 128)]))
    T['shop'] = (im, (6, 4), 0); im = Image.new('RGB', (256, 256)); louv(ImageDraw.Draw(im), 0, 0, 256, 256, 12, (92, 84, 78), (40, 38, 38)); T['louv'] = (im, (4, 4), 0)
    for k, c, c2 in (('apw', (236, 236, 233), (214, 214, 210)), ('apb', (216, 204, 188), (196, 183, 166))):      # 아파트 창(7.2 × 5.8m = 2칸 × 2층)
        im = grid(noise(512, 412, c, 3, 2), 36, 34.3, c2); d = ImageDraw.Draw(im)
        for j in range(2):
            o = j * 206; d.rectangle([0, o + 196, 512, o + 205], fill=c2)
            for x0, x1, n in ((22, 190, 3), (214, 300, 2), (330, 496, 3)): glass(d, x0, o + 44, x1, o + 160, n, 1, (244, 245, 244), 4, random.choice([(92, 150, 166), (78, 134, 152), (108, 164, 178)])); d.rectangle([x0, o + 124, x1, o + 128], fill=(240, 241, 240)); d.rectangle([x0 - 3, o + 160, x1 + 3, o + 168], fill=c2)
        T[k] = (im, (7.2, 5.8), 0); T[k + 'p'] = (grid(noise(256, 206, c, 3, 2), 42.6, 34.3, c2), (3.6, 2.9), 0)
    im = Image.new('RGB', (128, 206)); glass(ImageDraw.Draw(im), 0, 0, 128, 206, 2, 2, (188, 204, 214), 4, (70, 124, 168)); T['bgl'] = (im, (2.4, 2.9), 0)
    T['asphalt'] = (noise(256, 256, (84, 85, 88), 7, 5), (6, 6), 0); T['conc'] = (noise(256, 256, (168, 165, 158), 6, 8), (6, 6), 0)
    T['paver'] = (grid(noise(384, 384, (206, 199, 186), 5, 5), 32, 32, (184, 177, 165)), (4.8, 4.8), 0); im = T['paver'][0]; d = ImageDraw.Draw(im); [d.rectangle([x, 0, x + 31, 383], fill=(176, 172, 166)) for x in (0,)]; grid(im, 32, 32, (168, 162, 152))
    T['gran'] = (grid(noise(384, 384, (196, 184, 174), 6, 5), 48, 48, (172, 160, 150)), (4.8, 4.8), 0); T['granp'] = (grid(noise(256, 256, (206, 150, 130), 6, 5), 32, 32, (178, 126, 108)), (3.2, 3.2), 0); T['tile'] = (grid(noise(256, 256, (150, 140, 130), 5, 4), 64, 64, (122, 113, 104)), (4.8, 4.8), 0)
    T['grass'] = (noise(256, 256, (104, 132, 70), 13, 12), (6, 6), 0); T['roofc'] = (grid(noise(256, 256, (204, 202, 196), 4, 5), 64, 64, (188, 186, 180)), (8, 8), 0)
    a = np.array(noise(256, 256, (176, 142, 120), 6, 4)).astype(float); q = R.random(64).repeat(4); a *= (1 - .32 * (q > .5))[None, :, None]; a[:10] = a[-10:] = (186, 146, 128); T['rib'] = (Image.fromarray(a.astype(np.uint8)), (3.2, 3.2), 0)      # 빗살 콘크리트 옹벽
    im = noise(256, 256, (196, 152, 138), 6, 5); d = ImageDraw.Draw(im)
    for j in range(8):
        for i in range(-1, 5): d.rounded_rectangle([i * 64 + (32 if j % 2 else 0) + 3, j * 32 + 3, i * 64 + (32 if j % 2 else 0) + 60, j * 32 + 28], 4, fill=(222, 208, 198))
    T['blk'] = (im, (3.2, 1.6), 0)
    im = noise(256, 256, (206, 150, 136), 7, 4); d = ImageDraw.Draw(im); [d.rectangle([x, 0, x + 31, 255], fill=(178, 172, 168)) for x in range(0, 256, 64)]; T['strp'] = (im, (6, 6), 0)      # 21길 쪽 분홍·회색 세로줄 담
    im = noise(640, 320, (222, 192, 156), 3, 3); d = ImageDraw.Draw(im); d.rectangle([320, 0, 640, 320], fill=(160, 70, 52))      # 데크 밑 뒷벽: 루버창 / 붉은 벽에 나무 그림
    for i in range(3): louv(d, 18 + i * 102, 60, 104 + i * 102, 290, 9, (122, 112, 104), (62, 58, 56)); louv(d, 336 + i * 102, 20, 420 + i * 102, 100, 9, (140, 130, 122), (70, 62, 58))
    for cx, h, c in ((370, 120, (236, 226, 214)), (430, 90, (214, 160, 120)), (500, 130, (236, 226, 214)), (560, 84, (214, 160, 120)), (606, 110, (236, 226, 214))):
        d.line([(cx, 306), (cx, 306 - h * .5)], fill=c, width=11); [d.line([(cx, 306 - h * f), (cx + s * h * .36, 306 - h * (f + .5))], fill=c, width=7) for f in (.25, .42) for s in (1, -1)]; d.line([(cx, 306 - h * .5), (cx + 3, 306 - h)], fill=c, width=7)
    T['back'] = (im, (20, 5.0), 0)
    im = Image.new('RGB', (128, 128), (226, 220, 206)); d = ImageDraw.Draw(im); [d.line([(x, 0), (x, 128)], fill=(200, 192, 178), width=2) for x in range(0, 128, 10)]; T['sof'] = (im, (2.4, 2.4), 0)
    def al(w, h): im = Image.new('RGBA', (w, h), (190, 193, 195, 0)); return im, ImageDraw.Draw(im)
    im, d = al(256, 128); c = (196, 200, 202, 255); [d.rectangle([0, yy, 256, yy + 5], fill=c) for yy in (16, 34, 52, 70, 88, 106)]; d.rectangle([0, 0, 256, 11], fill=c); d.rectangle([0, 0, 11, 128], fill=c); T['rail'] = (im, (2.2, 1.1), 1)
    im, d = al(256, 256); c = (34, 34, 36, 255); [d.rectangle([x, 10, x + 7, 256], fill=c) for x in range(4, 256, 32)]; [d.rectangle([0, yy, 256, yy + 8], fill=c) for yy in (40, 226)]; d.ellipse([100, 92, 164, 156], outline=c, width=8); d.polygon([(132, 104), (150, 124), (132, 146), (114, 124)], fill=(196, 160, 70, 255)); T['iron'] = (im, (2.4, 1.6), 1)
    im = Image.new('RGBA', (256, 256), (196, 220, 224, 70)); d = ImageDraw.Draw(im); [d.rectangle([x, 0, x + 9, 256], fill=(140, 146, 150, 255)) for x in (0,)]; [d.rectangle([0, yy, 256, yy + 7], fill=(150, 156, 160, 255)) for yy in (0, 124, 249)]; T['nwall'] = (im, (2.4, 2.6), 2)
    return T
# ── 간판 ── 이름: (글자, 글자색, 바탕색(None = 투명), 가로 m, 세로 m, 묶음, 글꼴)
W_, K_ = '#ffffff', '#1c1c1e'
SG = {
 'mega1': ('베네치아메가몰', '#3b3f46', '#e9ebeb', 8.2, 1.5, '모서리 원통', BD), 'vmm': ('VENEZIA MEGA MALL', W_, None, 11, 1.1, '북쪽 정문', SE), 'vmk': ('베네치아 메가몰', W_, '#5b463f', 5.2, .9, '북쪽 정문', BD), 'mega2': ('베네치아메가몰', '#3b3f46', None, 9, 1.4, '모서리 원통', BD),
 'emart': ('emart', K_, '#ffc21a', 6.4, 1.9, '이마트', BK), 'em2': ('emart 매장 입구', K_, '#ffc21a', 5.2, 1.0, '이마트', BK), 'em3': ('emart 매장위치 B2', W_, '#4a4643', 1.7, 3.2, '이마트', BK), 'gate11': ('GATE 11', W_, '#5b463f', 2.4, .8, '이마트', BD),
 'shabu': ('SHABU GARDEN', W_, '#2f6b3c', 6, 1.0, '북쪽 가게', BK), 'lee': ('이철헤어커커', W_, '#2a2a2c', 5, 1.0, '북쪽 가게', BD), 'sbux': ('STARBUCKS', W_, '#1e5b41', 6.4, 1.1, '북쪽 가게', BK), 'kyung': ('경희베네치아한의원', '#2c6b3a', '#f4f2ea', 6.4, 1.0, '북쪽 가게', BD), 'attic': ('미니창고 다락', '#e0662c', '#f6f3ee', 4.4, .9, '북쪽 가게', BK), 'yoga': ('위드제니요가', W_, '#8a5a86', 4.4, .9, '북쪽 가게', BD), 'kit': ('깃대봉냉면', '#c9302c', '#fbf7ee', 4.6, 1.0, '북쪽 가게', BK), 'deal': ('디얼스헤어', W_, '#35343a', 4.4, .9, '북쪽 가게', BD), 'comp': ('컴포즈커피', K_, '#ffd51f', 5, 1.0, '북쪽 가게', BK), 'alice': ('바이앨리스', '#57463c', '#efe6d8', 4.6, 1.0, '북쪽 가게', BD), 'spa': ('황금스파', '#f6d14a', '#5a2b22', 5, 1.1, '북쪽 가게', BK), 'ghfit': ('GH 피트니스', W_, '#25272b', 5.4, 1.0, '북쪽 가게', BK), 'styles': ('스타일바이에스', W_, '#7a6a60', 5, .9, '북쪽 가게', BD),
 'ibk': ('IBK기업은행', W_, '#1f5fa8', 7, 1.2, '서쪽 모서리', BK), 'chick': ('치킨매니아', W_, '#c8342c', 4.6, 1.0, '서쪽 모서리', BK),
 'gdr': ('GDR 골프아카데미', W_, '#1f2226', 5.4, 1.0, '동쪽 모서리', BK), 'kal': ('명동칼국수 샤브샤브', W_, '#a8352a', 6, 1.0, '동쪽 모서리', BK), 'pharm': ('열린약국', W_, '#2f8a4c', 3.8, 1.0, '동쪽 모서리', BK),
 'pari': ('PARIS BAGUETTE', W_, '#18386e', 7, 1.1, '난계로 쪽', BD), 'woori': ('우리은행', W_, '#1b6fb8', 4.8, 1.1, '난계로 쪽', BK), 'kim': ('바르다김선생', W_, '#6b4a34', 5, 1.0, '난계로 쪽', BD), 'dent': ('서울헤아림치과의원', W_, '#4b4f55', 6.6, 1.0, '난계로 쪽', BD), 'tempo': ('tempo coffee', W_, None, 5.6, 1.2, '난계로 쪽', BK),
 't1': ('24시 사우나·찜질방', '#e3568a', '#f5f1ec', 3.6, .8, '간판탑', BK), 't2': ('황금스파 헬스', '#f4cf45', '#43302a', 3.6, .8, '간판탑', BK), 't3': ('골프존파크', W_, '#3a8a46', 3.6, .8, '간판탑', BK), 't4': ('24시 볼링장 B1', '#2d4fa4', '#f6f6f4', 3.6, .8, '간판탑', BK), 't5': ('PT STUDIO', W_, '#2a2b2e', 3.6, .8, '간판탑', BD), 't6': ('No Brand Burger', K_, '#f7d21e', 3.6, .8, '간판탑', BK), 't7': ('I.M 필라테스', '#e9c27a', '#2c2c30', 3.6, .8, '간판탑', BD), 't8': ('PHO MEIN 포메인', W_, '#2e6a44', 3.6, .8, '간판탑', BD),
 'sams': ('삼성부동산', W_, '#22386f', 5, .95, '상가 아랫길', BK), 'solm': ('솔뫼부동산', '#d8342c', '#f3efe2', 4.6, .95, '상가 아랫길', BK), 'style': ('Style By S', W_, '#3a3336', 3.8, .95, '상가 아랫길', BD), 'gimb': ('초온김밥', '#3b2a1c', '#f4cf3c', 3.8, .95, '상가 아랫길', BK), 'hanna': ('한나식빵 & 커피', W_, '#ec7f34', 6.4, 1.0, '상가 아랫길', BK), 'tenn': ('TIME TENNIS ACADEMY', '#2d2f33', '#d9dcdd', 6.2, .95, '상가 아랫길', BD), 'gs': ('GS25', W_, '#1f6fb5', 4.4, 1.0, '상가 아랫길', BK), 'roy': ('로이민헤어', W_, '#2c2d31', 4.2, .9, '상가 아랫길', BD), 'mar': ('마르떼헤어', W_, '#5c4f63', 4.2, .9, '상가 아랫길', BD),
 'lotte': ('LOTTE CASTLE', '#26221f', None, 7.4, .95, '아파트', SE), 'lcv': ('롯데캐슬 베네치아', '#f6ebe0', None, 5.6, .8, '아파트', SE), 'apt': ('아파트 입구', W_, '#33302e', .8, 3.0, '아파트', BD), 'guide': ('« 아파트  |  베네치아메가몰 »', '#4a4a4a', '#eceae6', 4.4, 1.1, '아파트', BD),
 'pin': ('높이제한 2.0M   입구 IN ↑', W_, '#5a3440', 6, .7, '주차장', BD), 'pmall': ('베네치아메가몰 주차장', W_, '#3b3634', 1.5, 1.7, '주차장', BD), 'p2m': ('위험 높이제한 2m', W_, '#e0506a', 1.5, 1.2, '주차장', BK), 'inb': ('납품차량 →', '#c02c2c', '#f2f0ec', 1.5, 1.2, '주차장', BK)}
SG.update({'n' + k: (k, '#3c3f45', None, 4.8, 2.5, '동 번호', BK) for k in ('101', '102', '103', '104', '105', '106')}); SG.update({'e' + k: (k, '#d9b25a', None, 1.5, .8, '동 번호', SE) for k in ('101', '102', '103', '104', '105')})
FIXED = {k for k in SG if k[1:].isdigit() and k[0] in 'ne'}
def sign_img(k, w, h):
    t, fg, bg, _, _, _, f = SG[k]; im = Image.new('RGBA', (w, h), bg or (fg + '00')); d = ImageDraw.Draw(im); vert = h > w * 1.3
    if vert: ls = list(t.replace(' ', '')) if k == 'apt' else t.split()
    else: ls = [t] if w > h * 2.6 or len(t) < 6 else t.split(' ')
    s = 200; F = font(f, s); bw = max(d.textlength(l, F) for l in ls); k_ = min(w * .88 / bw, h * (.66 if len(ls) == 1 else .84) / (len(ls) * s * 1.02)); F = font(f, s * k_); lh = s * k_ * 1.08; y = h / 2 - lh * (len(ls) - 1) / 2
    for l in ls: d.text((w / 2, y), l, font=F, fill=fg, anchor='mm'); y += lh
    return im
def atlas(P=1024):                                      # 1024 그림 몇 장에 줄 맞춰 담는다 → (그림들, 칸)
    pg, C, x, y, rh = [Image.new('RGBA', (P, P), (255, 255, 255, 0))], {}, 4, 4, 0
    def sz(k): w, h = SG[k][3:5]; q = min(64, 1010 / w, 480 / h) if k not in ('mega1',) else 74; return int(w * q), int(h * q)
    for k in sorted(SG, key=lambda k: -sz(k)[1]):
        w, h = sz(k)
        if x + w > P - 4: x = 4; y += rh + 6; rh = 0
        if y + h > P - 4: pg.append(Image.new('RGBA', (P, P), (255, 255, 255, 0))); x = y = 4; rh = 0
        pg[-1].paste(sign_img(k, w, h), (x, y)); C[k] = (len(pg) - 1, x, y, w, h); x += w + 6; rh = max(rh, h)
    return pg, C
if __name__ == '__main__':
    T = tex(); W = Image.new('RGB', (1900, 1500), (90, 90, 90)); x = y = h = 0
    for k, (im, _, a) in T.items():
        q = im.copy(); q.thumbnail((300, 300)); 
        if x + q.width > 1900: x = 0; y += h + 4; h = 0
        W.paste(q.convert('RGB'), (x, y), q if a else None); x += q.width + 4; h = max(h, q.height)
    W.save('/home/claude/venezia/tex.png'); pg, C = atlas(); print(len(pg), len(C)); q = Image.new('RGB', (1024 * len(pg), 1024), (120, 120, 130)); [q.paste(p, (1024 * i, 0), p) for i, p in enumerate(pg)]; q.resize((q.width // 2, 512)).save('/home/claude/venezia/signs.png')

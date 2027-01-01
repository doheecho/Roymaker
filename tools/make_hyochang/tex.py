# 재질과 그림(모두 코드로 그린다). make_theater/mesh.py의 Mesh를 쓰고 재질 목록만 바꾼다
import sys, os, random, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
_H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(_H, '../make_theater'))
import mesh as MS; sys.path.pop(0)
from mesh import Mesh, noise, tiles, blocks, bricks, flag, conc, stone
SER = '/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'; SAN = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'; NG = SAN      # NG = 안내문 글꼴
def ft(p, n): return ImageFont.truetype(p, n, index=1) if p.endswith('ttc') else ImageFont.truetype(p, n)
# ── 바닥 ──
def speck(base, amp, seed, blur, spots, n=256):         # 얼룩 섞인 땅
    a = np.asarray(noise(n, base, amp, seed, blur), float); r = np.random.RandomState(seed)
    for c, k, rr in spots:
        m = Image.new('L', (n, n), 0); d = ImageDraw.Draw(m)
        for _ in range(k): x, y, q = r.randint(0, n), r.randint(0, n), r.randint(1, rr + 1); [d.ellipse((x + i - q, y + j - q * .7, x + i + q, y + j + q * .7), fill=r.randint(60, 190)) for i in (-n, 0, n) for j in (-n, 0, n)]
        w = np.asarray(m.filter(ImageFilter.GaussianBlur(.7)), float)[..., None] / 255; a = a * (1 - w) + np.array(c) * w
    return Image.fromarray(np.uint8(np.clip(a, 0, 255)))
def turf():
    a = np.asarray(noise(256, (62, 122, 66), 6, 11), float); a[:, :128] *= 1.1; return Image.fromarray(np.uint8(np.clip(a, 0, 255)))
def pav(c1, c2, joint, seed, w=32, h=16): return tiles(256, w, h, [c1, c2, tuple(int((a + b) / 2) for a, b in zip(c1, c2))], [4, 2, 3], seed, joint)
# ── 한옥 ──
def giwa():                                             # 기와골: 세로 수키와와 가로 겹침선
    im = Image.new('RGB', (256, 256)); a = np.zeros((256, 256, 3)); x = np.arange(256) % 32; t = np.where(x < 15, np.sin((x + .5) / 15 * np.pi) * .9 + .25, .32 - .12 * np.sin((x - 15) / 17 * np.pi)); a += (np.array((112, 114, 117)) * (.42 + .78 * t[:, None]))[None]; r = np.random.RandomState(5)
    for y in range(0, 256, 32): a[y:y + 3] *= .55; a[y + 3:y + 6] *= 1.12
    a *= 1 + (np.repeat(np.repeat(r.rand(8, 16), 32, 0), 16, 1)[..., None] - .5) * .22; return Image.fromarray(np.uint8(np.clip(a + r.randn(256, 256, 1) * 4, 0, 255)))
def rafter():                                           # 처마 밑: 초록 서까래와 붉은 개판
    im = Image.new('RGB', (256, 256), (146, 66, 48)); d = ImageDraw.Draw(im)
    for x in range(0, 256, 64): d.rectangle((x + 12, 0, x + 46, 256), fill=(46, 112, 88)); d.rectangle((x + 16, 0, x + 24, 256), fill=(66, 138, 108)); d.rectangle((x + 12, 214, x + 46, 256), fill=(208, 168, 92)); d.rectangle((x + 12, 196, x + 46, 206), fill=(200, 84, 60)); d.ellipse((x + 20, 224, x + 38, 244), fill=(40, 70, 120))
    return im
def dancheong():                                        # 창방 단청: 초록 바탕에 머리초
    im = Image.new('RGB', (512, 128), (38, 104, 84)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 512, 9), fill=(206, 112, 70)); d.rectangle((0, 118, 512, 128), fill=(206, 112, 70)); d.rectangle((0, 10, 512, 14), fill=(240, 236, 220)); d.rectangle((0, 113, 512, 117), fill=(240, 236, 220))
    for s in (0, 1):
        g = lambda x: x if not s else 511 - x; R = lambda a, b: (min(g(a), g(b)), 15, max(g(a), g(b)), 112); d.rectangle(R(0, 18), fill=(176, 58, 44)); d.rectangle(R(20, 30), fill=(236, 196, 110)); d.rectangle(R(32, 44), fill=(44, 78, 136))
        for k, c in enumerate(((240, 236, 220), (200, 84, 60), (236, 180, 96), (44, 78, 136), (240, 236, 220), (190, 66, 52))): q = 46 - k * 8; d.ellipse((g(96) - q, 64 - q, g(96) + q, 64 + q), fill=c)
        d.polygon([(g(140), 18), (g(176), 64), (g(140), 110)], fill=(206, 112, 70)); d.polygon([(g(148), 30), (g(168), 64), (g(148), 98)], fill=(240, 220, 170))
    d.rectangle((188, 30, 324, 98), fill=(52, 128, 104)); d.rectangle((196, 38, 316, 90), fill=(170, 60, 46)); return im
def plank(c=(146, 40, 34), stud=True):                  # 붉은 널문과 쇠못
    im = noise(256, c, 5, 21); d = ImageDraw.Draw(im); [d.rectangle((x, 0, x + 2, 256), fill=tuple(int(v * .55) for v in c)) for x in range(0, 256, 43)]
    if stud: [d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(40, 34, 32)) for x in range(21, 256, 43) for y in (30, 108, 186, 240)]
    d.rectangle((0, 0, 255, 255), outline=(70, 20, 18), width=6); return im
def lattice():                                          # 띠살문: 붉은 틀에 흰 창호지
    im = Image.new('RGB', (256, 384), (150, 44, 36)); d = ImageDraw.Draw(im); d.rectangle((20, 20, 236, 268), fill=(238, 234, 222)); G = (52, 104, 82)
    for x in range(20, 237, 24): d.rectangle((x - 2, 20, x + 2, 268), fill=G)
    for y0 in (30, 128, 226): [d.rectangle((20, y0 + k * 9, 236, y0 + k * 9 + 3), fill=G) for k in range(4)]
    d.rectangle((24, 290, 232, 364), fill=(126, 34, 30)); d.rectangle((0, 0, 255, 383), outline=(96, 26, 24), width=8); d.rectangle((126, 0, 130, 384), fill=(96, 26, 24)); return im
def sagoseok():                                         # 사괴석 담: 네모 화강석과 흰 줄눈
    im = Image.new('RGB', (256, 256), (226, 221, 208)); d = ImageDraw.Draw(im); r = random.Random(9)
    for j in range(0, 256, 32):
        for i in range(-32, 256, 32): t = r.randint(-16, 14); o = (j // 32 % 2) * 16; d.rounded_rectangle((i + o + 3, j + 3, i + o + 29, j + 29), 3, fill=(166 + t, 158 + t, 146 + t))
    return im
# ── 건물 ──
def granw(c=(206, 203, 196), w=128, h=64, seed=14):     # 화강석 판(기념관 벽)
    im = noise(512, c, 5, seed); a = np.asarray(im, float); r = np.random.RandomState(seed)
    for j in range(0, 512, h):
        for i in range(0, 512, w): a[j:j + h, i:i + w] *= 1 + r.uniform(-.035, .035)
    im = Image.fromarray(np.uint8(np.clip(a, 0, 255))); d = ImageDraw.Draw(im); J = tuple(int(v * .74) for v in c); [d.rectangle((0, y, 512, y + 2), fill=J) for y in range(0, 512, h)]; [d.rectangle((x, 0, x + 2, 512), fill=J) for x in range(0, 512, w)]; return im
def obrick():                                           # 운동장 앞면의 주황 벽돌
    im = Image.new('RGB', (256, 256), (196, 160, 128)); d = ImageDraw.Draw(im); r = random.Random(3)
    for j in range(0, 256, 16):
        for i in range(-32, 256, 32): t = r.randint(-20, 18); o = (j // 16 % 2) * 16; d.rectangle((i + o + 1, j + 1, i + o + 30, j + 14), fill=(198 + t, 118 + t, 74 + t // 2))
    return im
def tglass(c=(104, 158, 156), fr=(66, 76, 80), n=2):      # 유리창 띠
    im = noise(256, c, 2, 4, 2); a = np.asarray(im, float) * np.linspace(1.22, .84, 256)[:, None, None]; im = Image.fromarray(np.uint8(np.clip(a, 0, 255))); d = ImageDraw.Draw(im); d.polygon([(30, 0), (90, 0), (10, 256), (-50, 256)], fill=tuple(min(255, v + 26) for v in c)); d.rectangle((0, 0, 255, 255), outline=fr, width=5); [d.rectangle((256 * k // n - 2, 0, 256 * k // n + 2, 256), fill=fr) for k in range(1, n)]; d.rectangle((0, 196, 256, 200), fill=fr); return im
def wins(wall, n=2, seed=5):                              # 창 두 칸이 난 한 층
    im = noise(256, wall, 4, seed); d = ImageDraw.Draw(im); w = 256 // n
    for k in range(n): x = k * w; d.rectangle((x + w * .16, 70, x + w * .84, 182), fill=(70, 88, 100)); d.polygon([(x + w * .3, 70), (x + w * .5, 70), (x + w * .3, 182), (x + w * .16, 182), (x + w * .16, 140)], fill=(96, 116, 128)); d.rectangle((x + w * .16, 70, x + w * .84, 182), outline=(224, 224, 220), width=4); d.rectangle((x + w * .49, 70, x + w * .51, 182), fill=(224, 224, 220)); d.rectangle((x + w * .12, 184, x + w * .88, 190), fill=tuple(int(v * .8) for v in wall))
    d.rectangle((0, 250, 256, 256), fill=tuple(int(v * .84) for v in wall)); return im
def seamr(c, seed=44):
    im = noise(256, c, 3, seed); d = ImageDraw.Draw(im); [(d.rectangle((x, 0, x + 3, 256), fill=tuple(int(v * .7) for v in c)), d.rectangle((x + 4, 0, x + 6, 256), fill=tuple(min(255, int(v * 1.12)) for v in c))) for x in range(0, 256, 64)]; return im
def solar():
    im = Image.new('RGB', (128, 128), (30, 42, 74)); d = ImageDraw.Draw(im); [d.line((k, 0, k, 128), fill=(62, 78, 112)) for k in range(0, 128, 16)]; [d.line((0, k, 128, k), fill=(62, 78, 112)) for k in range(0, 128, 16)]; d.rectangle((0, 0, 127, 127), outline=(182, 188, 196), width=3); return im
def net(c=(60, 120, 90), a=150):
    im = Image.new('RGBA', (64, 64), c + (0,)); d = ImageDraw.Draw(im); [d.line((k, 0, k, 64), fill=c + (a + 60,), width=2) for k in range(0, 64, 16)]; [d.line((0, k, 64, k), fill=c + (a + 60,), width=2) for k in range(0, 64, 16)]; return im
def taegeuk(w=900):                                     # 태극기(국기법 비례 3:2)
    k = 4; W, H = w, w * 2 // 3; im = Image.new('RGB', (W * k // 2, H * k // 2), 'white'); d = ImageDraw.Draw(im); s = W * k // 2 / 36.; cx, cy = 18 * s, 12 * s; R = 6 * s; an = np.arctan2(2, 3); u = np.array((np.cos(an), np.sin(an))); RD, BL = (205, 46, 58), (0, 71, 160)
    a0 = np.degrees(an); d.pieslice((cx - R, cy - R, cx + R, cy + R), a0 + 180, a0 + 360, fill=RD); d.pieslice((cx - R, cy - R, cx + R, cy + R), a0, a0 + 180, fill=BL); [d.ellipse((cx + e * u[0] * R / 2 - R / 2, cy + e * u[1] * R / 2 - R / 2, cx + e * u[0] * R / 2 + R / 2, cy + e * u[1] * R / 2 + R / 2), fill=c) for e, c in ((-1, RD), (1, BL))]
    L, T, G, D_ = 6 * s, s, s / 2, 12 * s
    for ex, ey, b in ((-1, -1, (1, 1, 1)), (1, 1, (0, 0, 0)), (1, -1, (0, 1, 0)), (-1, 1, (1, 0, 1))):      # 건(왼위) 곤(오른아래) 감(오른위) 리(왼아래)
        v = np.array((ex * np.cos(an), ey * np.sin(an))); p = np.array((-v[1], v[0]))
        for i, f in enumerate(b):
            c = np.array((cx, cy)) + v * (D_ * .75 + (i * (T + G)) + T / 2)
            for q0, q1 in ([(-L / 2, L / 2)] if f else [(-L / 2, -G / 2), (G / 2, L / 2)]): d.polygon([tuple(c + p * a + v * t) for a, t in ((q0, -T / 2), (q1, -T / 2), (q1, T / 2), (q0, T / 2))], fill=(16, 16, 16))
    return im.resize((W, H), Image.LANCZOS)
# ── 글자 ──
def vtext(t, bg, fg, font=SER, w=128, pad=.1, ch=None):  # 세로쓰기
    n = len(t); c = int(w * .74) if ch is None else ch; H = int(n * c * 1.12 + w * pad * 2); im = Image.new('RGBA' if bg is None else 'RGB', (w, H), (fg + (0,)) if bg is None else bg); d = ImageDraw.Draw(im); [d.text((w / 2, w * pad + c * 1.12 * (i + .5)), x, font=ft(font, c), fill=fg, anchor='mm') for i, x in enumerate(t)]; return im
def htext(t, bg, fg, font=SAN, h=128, sp=0, pad=.35, k=.72):
    f = ft(font, int(h * k)); W = int(sum(f.getlength(x) + sp for x in t) - sp + h * pad * 2); im = Image.new('RGBA' if bg is None else 'RGB', (W, h), (fg + (0,)) if bg is None else bg); d = ImageDraw.Draw(im); x = h * pad
    for c in t: d.text((x, h / 2), c, font=f, fill=fg, anchor='lm'); x += f.getlength(c) + sp
    return im
def info(title, lines, bg=(232, 230, 224), fg=(44, 42, 40), w=420, h=300):
    im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im); d.text((w / 2, h * .13), title, font=ft(NG, 30), fill=fg, anchor='mm', stroke_width=1, stroke_fill=fg); d.line((w * .08, h * .23, w * .92, h * .23), fill=fg, width=2); [d.text((w * .08, h * (.33 + i * .115)), t, font=ft(NG, 19), fill=fg, anchor='lm') for i, t in enumerate(lines)]; d.rectangle((0, 0, w - 1, h - 1), outline=(150, 146, 138), width=5); return im
def plaque(t, bg=(30, 66, 58), fg=(238, 226, 190)):      # 현판(오른쪽부터 읽는다)
    im = Image.new('RGB', (420, 170), (150, 62, 46)); d = ImageDraw.Draw(im); d.rectangle((12, 12, 407, 157), fill=(214, 170, 96)); d.rectangle((20, 20, 399, 149), fill=bg); [d.text((90 + i * 120, 84), c, font=ft(SER, 100), fill=fg, anchor='mm') for i, c in enumerate(t[::-1])]; return im
def parkmap():                                          # 산책로 안내도: 부지 그림은 배치(layout)에서 그린다
    import layout as Y
    im = Image.new('RGB', (760, 640), (28, 84, 66)); d = ImageDraw.Draw(im); d.text((380, 52), '효창공원 산책로 안내도', font=ft(NG, 50), fill=(244, 244, 236), anchor='mm', stroke_width=1, stroke_fill=(244, 244, 236)); d.rectangle((26, 100, 734, 614), fill=(214, 226, 208)); b = Y.SITE.bounds; k = min(660 / (b[2] - b[0]), 480 / (b[3] - b[1])); ox = 380 - (b[0] + b[2]) / 2 * k; oy = 358 - (b[1] + b[3]) / 2 * k; P = lambda g: [(x * k + ox, z * k + oy) for x, z in g]
    d.polygon(P(Y.SITE.exterior.coords), fill=(126, 170, 104)); d.polygon(P(Y.STO.exterior.coords), fill=(226, 224, 216)); d.polygon(P(Y.STI.exterior.coords), fill=(186, 96, 72)); d.polygon(P(Y.GRASS.exterior.coords), fill=(76, 136, 78)); [d.polygon(P(g.exterior.coords), fill=(196, 192, 186)) for g in (Y.MUS, Y.MUH, Y.SEN, Y.WEL)]; d.polygon(P(Y.SHR.exterior.coords), fill=(160, 192, 130)); d.polygon(P(Y.POND.exterior.coords), fill=(92, 142, 182))
    for n, q, w, m, _ in Y.PATHS: d.line(P(Y.SL(*q).coords), fill=(232, 88, 52) if n == '둘레 산책로' else (246, 238, 214), width=6 if n == '둘레 산책로' else 4)
    for t, p in (('백범김구묘', Y.TKIM.c), ('의열사', Y.SHC), ('삼의사묘', Y.T3.c), ('임정요인묘', Y.TIM.c), ('백범김구기념관', Y.D(1150, 890)), ('효창운동장', Y.STC), ('원효대사상', Y.WON), ('이봉창의사상', Y.LEE), ('위령탑', Y.BAN)): x, y = P([tuple(p)])[0]; w = ft(NG, 19).getlength(t) / 2 + 5; d.rounded_rectangle((x - w, y - 13, x + w, y + 13), 6, fill=(250, 250, 244)); d.text((x, y), t, font=ft(NG, 19), fill=(40, 52, 46), anchor='mm')
    return im
def fine():                                             # 비석 받침의 잔글씨 판(읽히지 않는 크기라 획만)
    im = Image.new('RGB', (330, 150), (52, 56, 64)); d = ImageDraw.Draw(im); r = random.Random(4)
    for x in range(312, 14, -15):
        for y in range(12, 138 - (r.randint(0, 50) if x < 60 else 0), 12): d.rectangle((x - 4, y, x + 4, y + 1), fill=(150, 148, 140)); d.rectangle((x - r.randint(1, 3), y - 3, x, y + 5), fill=(138, 136, 128)); d.rectangle((x - 3, y + 4, x + 3, y + 5), fill=(122, 121, 115))
    return im
W_ = '#ffffff'
def T(f, seg, r=.9, ds=0, m=0., mode=None): return (f, seg, W_, r, m, ds) + ((mode,) if mode else ())
SIGNT = {
 's_std': lambda: htext('효창운동장', None, (244, 242, 236), SAN, 200, 70), 's_stde': lambda: htext('HYO CHANG STADIUM', None, (244, 242, 236), SAN, 90, 3), 's_mus': lambda: htext('백범김구기념관', None, (128, 98, 54), SER, 150, 26), 's_musd': lambda: htext('전 시 관', None, (236, 236, 232), SAN, 90, 4), 's_conv': lambda: htext('컨벤션홀', None, (70, 72, 74), SAN, 90, 6),
 's_tow1': lambda: vtext('백범김구기념관', (44, 122, 176), (246, 250, 252), NG, 160), 's_tow2': lambda: vtext('효창공원', (26, 34, 50), (240, 242, 244), SER, 130), 's_gate': lambda: vtext('효창공원', None, (60, 56, 50), SER, 128),
 's_sa': lambda: plaque('義烈祠'), 's_mun': lambda: plaque('義烈門'), 's_chang': lambda: plaque('彰烈門'),
 's_b1': lambda: vtext('安重根義士假墓', (36, 37, 40), (226, 222, 210)), 's_b2': lambda: vtext('義士李奉昌之墓', (44, 50, 62), (226, 222, 210)), 's_b3': lambda: vtext('義士尹奉吉之墓', (44, 50, 62), (226, 222, 210)), 's_b4': lambda: vtext('義士白貞基之墓', (44, 50, 62), (226, 222, 210)), 's_b5': lambda: vtext('曺成煥之墓', (44, 50, 62), (226, 222, 210)), 's_b6': lambda: vtext('李東寧之墓', (44, 50, 62), (226, 222, 210)), 's_b7': lambda: vtext('車利錫之墓', (44, 50, 62), (226, 222, 210)), 's_bk': lambda: vtext('大韓民國臨時政府主席白凡金九之墓', None, (62, 60, 56), SER, 110), 's_bt': fine, 's_y1': lambda: htext('遺', None, (92, 88, 80), SER, 110, 0, .1, .9), 's_y2': lambda: htext('芳', None, (92, 88, 80), SER, 110, 0, .1, .9), 's_y3': lambda: htext('百', None, (92, 88, 80), SER, 110, 0, .1, .9), 's_y4': lambda: htext('世', None, (92, 88, 80), SER, 110, 0, .1, .9),
 's_lee': lambda: vtext('李奉昌義士像', (40, 46, 54), (214, 208, 192)), 's_ban': lambda: vtext('북한반공투사위령탑', None, (40, 40, 40), SER, 128), 's_taeg': taegeuk, 's_map': parkmap,
 's_w0': lambda: htext('원', (34, 36, 38), (224, 216, 196), SER, 110, 0, .15, .74), 's_w1': lambda: htext('효', (34, 36, 38), (224, 216, 196), SER, 110, 0, .15, .74), 's_w2': lambda: htext('대', (34, 36, 38), (224, 216, 196), SER, 110, 0, .15, .74), 's_w3': lambda: htext('사', (34, 36, 38), (224, 216, 196), SER, 110, 0, .15, .74), 's_w4': lambda: htext('상', (34, 36, 38), (224, 216, 196), SER, 110, 0, .15, .74),
 's_i1': lambda: info('백범 김구 선생의 묘', ['대한민국 임시정부 주석을 지낸', '백범 김구 선생(1876~1949)의 묘소.', '1949년 국민장으로 이곳에 모셨다.']), 's_i2': lambda: info('삼의사(三義士)의 묘', ['이봉창·윤봉길·백정기 의사의 묘소.', '1946년에 유해를 모셔 왔으며,', '맨 왼쪽은 안중근 의사의 유해를', '찾으면 모실 빈 무덤이다.']), 's_i3': lambda: info('임정 요인의 묘', ['대한민국 임시정부에서 일한', '조성환·이동녕·차리석 선생의 묘소.', '1948년에 이곳에 모셨다.']), 's_i4': lambda: info('의열사(義烈祠)', ['효창공원에 모신 일곱 분의', '영정을 모신 사당. 1990년에 세웠다.']),
 's_i5': lambda: info('이봉창 의사 동상', ['1932년 1월 8일 도쿄에서', '일왕을 향해 폭탄을 던진', '이봉창 의사를 기리는 동상.']), 's_i6': lambda: info('원효대사 동상', ['신라의 큰스님 원효대사를 기려', '1969년에 세운 동상.']), 's_shop': lambda: htext('매점', (54, 96, 78), (246, 244, 232), NG, 90, 10), 's_wc': lambda: htext('화장실', (46, 92, 148), (246, 248, 250), NG, 90, 6), 's_sen': lambda: htext('노인생애체험센터', None, (70, 72, 74), NG, 90, 4), 's_dong': lambda: htext('효창동주민센터', None, (40, 84, 140), NG, 90, 6)}
MASK = {'s_std', 's_stde', 's_mus', 's_musd', 's_conv', 's_gate', 's_bk', 's_y1', 's_y2', 's_y3', 's_y4', 's_ban', 's_sen', 's_dong'}
MAT = {'floor': T(lambda: speck((70, 78, 46), 9, 8, 1, [((118, 96, 62), 60, 5), ((54, 68, 36), 50, 9), ((132, 112, 70), 40, 3)]), 10, 1), 'grass': T(lambda: speck((98, 124, 62), 10, 6, 1, [((128, 136, 78), 50, 6)]), 9, 1), 'lawnt': T(lambda: speck((124, 138, 72), 9, 16, 1, [((158, 146, 88), 70, 7), ((96, 122, 58), 40, 6)]), 9, 1),
 'turf': T(turf, 11, 1), 'track': T(lambda: noise(128, (172, 78, 58), 7, 6), 4, .95), 'stonep': T(flag, 6), 'paver': T(lambda: pav((178, 166, 150), (164, 150, 134), (132, 122, 110), 2), 3.2), 'paverg': T(lambda: pav((158, 152, 144), (146, 140, 134), (118, 114, 108), 3), 3.2), 'sandp': T(lambda: pav((196, 174, 140), (182, 156, 122), (150, 130, 102), 4), 3.2), 'plz': T(lambda: tiles(512, 64, 64, [(226, 222, 212), (216, 211, 200), (233, 230, 222)], [6, 3, 2], 2, (196, 190, 178)), 9.6),
 'asph': T(lambda: noise(128, (94, 93, 94), 6, 9), 5, .95), 'gran': T(lambda: noise(128, (202, 198, 189), 7, 5), 3, .85, 1), 'grand': T(lambda: noise(128, (150, 147, 140), 9, 7), 3, .85, 1), 'conc': T(conc, 8, .88, 1), 'concf': T(lambda: noise(256, (196, 186, 166), 6, 23), 6, .95), 'rock': T(stone, 5, .95, 1), 'path': T(lambda: speck((150, 126, 92), 8, 31, 1, [((116, 96, 66), 60, 4), ((176, 152, 116), 40, 5)]), 6, 1), 'dirt': T(lambda: noise(128, (92, 78, 58), 8, 12), 4, 1), 'sand': T(lambda: speck((206, 178, 136), 6, 33, 1, [((190, 158, 116), 40, 5)]), 6, 1),
 'courtg': T(lambda: noise(128, (92, 146, 128), 4, 13), 4, .9), 'giwa': T(giwa, 2.56, .8, 1), 'rafter': T(rafter, 1.5, .9, 1), 'danc': T(dancheong, 0, .85, 1), 'plank': T(plank, 0, .8, 1), 'lattice': T(lattice, 0, .85, 1), 'sago': T(sagoseok, 1.6, .95, 1), 'granw': T(granw, 4.8, .8, 1), 'granl': T(lambda: granw((226, 224, 218), 256, 128, 15), 4.8, .75, 1), 'colm': T(lambda: granw((222, 220, 212), 512, 256, 17), 3.2, .75, 1),
 'obrick': T(obrick, 1.6, .9, 1), 'tglass': T(tglass, 0, .2, 1, .2), 'dglass': T(lambda: tglass((52, 66, 74), (34, 38, 42), 2), 0, .15, 1, .25), 'wwin': T(lambda: wins((214, 210, 200)), 0, .9, 1), 'bwin': T(lambda: wins((170, 168, 164), 2, 8), 0, .9, 1), 'roofb': T(lambda: seamr((116, 96, 88)), 4, .7, 1), 'roofw': T(lambda: noise(128, (214, 216, 218), 4, 41), 6, .8, 1), 'rooft': T(lambda: seamr((74, 164, 148)), 4, .55, 1), 'solar': T(solar, 1.3, .3, 1, .2), 'net': T(net, 1.6, .9, 1, 0., 'MASK'), 'wood': T(lambda: tiles(128, 128, 16, [(150, 118, 84), (138, 108, 78)], [1, 1], 4, (96, 74, 54)), 3, .9, 1),
 'paint': (None, 1, W_, .75, 0, 1), 'bronze': (None, 1, W_, .5, .45, 0), 'marble': (None, 1, W_, .4, 0, 0), 'metal': (None, 1, '#aeb6c0', .45, .35, 1), 'steel': (None, 1, '#c9ccce', .35, .6, 1), 'leaf': (None, 1, W_, 1, 0, 0), 'glassc': (None, 1, '#a9c6cf', .08, .1, 1, .3), 'water': (None, 1, '#4f7f86', .06, .2, 1, .72)}
AS = {}
def _mk(k, f): q = f(); AS[k] = q.width / q.height; return (lambda q=q: q)
for k, f in SIGNT.items(): MAT[k] = (_mk(k, f), 0, W_, .6, 0, 1) + (('MASK',) if k in MASK else ())
MS.MAT.clear(); MS.MAT.update(MAT)

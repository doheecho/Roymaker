# 무늬와 간판 그림. 간판은 글자만 있고 상표 도안은 없다(편집기로 넣는다). tex() → {이름: (그림, (가로 m, 세로 m), 투명 방식)}
import numpy as np, random, sys, os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_venezia')); import importlib.util as _u
_s = _u.spec_from_file_location('vz_btex', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_venezia/btex.py')); _b = _u.module_from_spec(_s); _s.loader.exec_module(_b)
from PIL import Image, ImageDraw
noise, grid, glass, louv, font, BK, BD, SE = _b.noise, _b.grid, _b.glass, _b.louv, _b.font, _b.BK, _b.BD, _b.SE
def tex():
    random.seed(7); T = {}; new = lambda w, h, c, a=5, b=6: noise(w, h, c, a, b)
    def brick(w, h, c, j, bw=18, bh=7): im = new(w, h, c, 9, 7); return grid(im, bw, bh, j, 1, True)
    sky = [(112, 138, 152), (88, 112, 126), (132, 156, 168), (70, 90, 102)]
    def win(d, x0, y0, x1, y1, n=2, fr=(226, 228, 226)): glass(d, x0, y0, x1, y1, n, 1, fr, 3, random.choice(sky))
    def ac(d, x, y): d.rectangle([x, y, x + 26, y + 19], fill=(214, 212, 204), outline=(140, 138, 132)); d.ellipse([x + 3, y + 2, x + 17, y + 17], fill=(96, 98, 98))
    # 위층 벽: 12m × 6m(2층)
    def apt(c, line, fn):
        im = new(768, 384, c, 5, 9); d = ImageDraw.Draw(im)
        for j in (0, 1): fn(d, j * 192)
        for j in (0, 1): d.rectangle([0, j * 192, 768, j * 192 + 13], fill=line)
        return im
    def fa(d, o):                                         # 세운: 콘크리트 틀 안 붉은 벽돌 + 창
        for i in range(4): x = i * 192; d.rectangle([x, o, x + 15, o + 192], fill=(198, 188, 168)); win(d, x + 52, o + 52, x + 156, o + 138, 3); random.random() < .4 and ac(d, x + 24, o + 150)
    im = brick(768, 384, (132, 78, 64), (106, 62, 52)); d = ImageDraw.Draw(im); [fa(d, o) for o in (0, 192)]; [d.rectangle([0, o, 768, o + 24], fill=(204, 194, 174)) for o in (0, 192)]; T['f_sewoon'] = (im, (12, 6), 0)
    def fb(d, o):                                         # 청계·대림: 베란다 새시가 이어진 아파트
        for i in range(3): x = i * 256; d.rectangle([x, o, x + 12, o + 192], fill=(168, 162, 148)); win(d, x + 22, o + 44, x + 240, o + 122, 4, (206, 208, 204)); d.rectangle([x + 22, o + 126, x + 240, o + 180], fill=random.choice([(186, 180, 164), (176, 172, 160), (194, 186, 168)])); random.random() < .5 and ac(d, x + 40 + random.randrange(150), o + 140)
    T['f_daerim'] = (apt((190, 184, 168), (150, 146, 134), fb), (12, 6), 0)
    def fc(d, o):                                         # 인현·진양: 크림색 벽, 푸른 창
        for i in range(4): x = i * 192; d.rectangle([x, o, x + 10, o + 192], fill=(206, 196, 166)); win(d, x + 30, o + 46, x + 170, o + 128, 3, (196, 206, 214)); random.random() < .5 and ac(d, x + 50 + random.randrange(80), o + 146)
    T['f_cream'] = (apt((222, 212, 182), (188, 178, 150), fc), (12, 6), 0)
    def fd(d, o):                                         # 삼풍: 회색 돌판 + 은색 창 상자
        for i in range(4): x = i * 192; d.rectangle([x + 42, o + 26, x + 160, o + 192], fill=(206, 214, 222)); glass(d, x + 52, o + 40, x + 150, o + 150, 2, 1, (232, 238, 242), 4, random.choice([(98, 140, 170), (116, 156, 184), (84, 124, 154)]))
    im = grid(new(768, 384, (134, 142, 150), 4, 5), 96, 64, (112, 120, 128), 2); d = ImageDraw.Draw(im); [fd(d, o) for o in (0, 192)]; T['f_sam'] = (im, (12, 6), 0); T['stG'] = (grid(new(384, 384, (138, 146, 153), 4, 5), 96, 64, (114, 121, 128), 2), (6, 6), 0)
    im = new(384, 384, (104, 110, 114), 20, 10); T['stD'] = (grid(im, 400, 64, (78, 84, 88), 2), (6, 6), 0)      # PJ: 거친 짙은 돌
    im = T['stD'][0].resize((384, 384)).copy(); im2 = Image.new('RGB', (768, 384)); im2.paste(im, (0, 0)); im2.paste(im, (384, 0)); d = ImageDraw.Draw(im2); [(d.rectangle([x + 40, 20, x + 128, 364], fill=(190, 202, 208)), glass(d, x + 52, 30, x + 118, 220, 1, 2, (214, 222, 226), 4, (104, 150, 160))) for x in (0, 192, 384, 576)]; T['f_pj'] = (im2, (12, 6), 0)
    im = Image.new('RGB', (512, 512)); glass(ImageDraw.Draw(im), 0, 0, 512, 512, 8, 4, (74, 84, 88), 4); T['pjg'] = (im, (12, 12), 0)
    im = Image.new('RGB', (512, 384)); d = ImageDraw.Draw(im); glass(d, 0, 0, 512, 384, 6, 3, (226, 232, 236), 5); T['lobby'] = (im, (12, 9), 0)
    im = Image.new('RGB', (128, 256)); louv(ImageDraw.Draw(im), 0, 0, 128, 256, 21, (78, 80, 82), (26, 27, 29)); T['louvB'] = (im, (4, 5), 0)
    im = grid(new(768, 384, (232, 234, 234), 2, 3), 64, 48, (208, 212, 213)); d = ImageDraw.Draw(im); [glass(d, 30, o, 738, o + 62, 14, 1, (238, 241, 241), 3, (96, 166, 172)) for o in (54, 246)]; T['f_pjw'] = (im, (18, 6.4), 0)
    # 2층 벽(3.5m), 3·4층 데크 가게
    im = new(768, 224, (206, 196, 170), 6, 12); d = ImageDraw.Draw(im); [(win(d, x + 30, 50, x + 150, 128, 3), ac(d, x + 50, 150), ac(d, x + 104, 152)) for x in range(0, 768, 192)]; d.rectangle([0, 200, 768, 224], fill=(176, 190, 166)); T['f2c'] = (im, (12, 3.5), 0)
    im = brick(768, 224, (112, 62, 56), (90, 50, 46)); d = ImageDraw.Draw(im); [(win(d, x + 30, 50, x + 150, 128, 3), ac(d, x + 50, 150), ac(d, x + 104, 152)) for x in range(0, 768, 192)]; d.rectangle([0, 200, 768, 224], fill=(196, 190, 176)); T['f2b'] = (im, (12, 3.5), 0)
    # 1층 가게(6m × 4m): 전자·조명·공구
    im = Image.new('RGB', (1536, 256), (60, 58, 56)); d = ImageDraw.Draw(im); r = random.Random(3)
    for k in range(6):
        x = k * 256; kind = ('light', 'tool', 'glass', 'light', 'shut', 'tool')[k]
        if kind == 'shut': louv(d, x + 8, 74, x + 248, 250, 8, (176, 180, 178), (146, 150, 149))
        elif kind == 'glass': glass(d, x + 8, 74, x + 248, 250, 3, 1, (190, 194, 196), 5, (112, 128, 132))
        else:
            d.rectangle([x + 8, 74, x + 248, 250], fill=(74, 62, 46) if kind == 'light' else (64, 66, 70))
            for sh in range(5):                           # 선반마다 물건을 줄지어 놓는다
                y = 92 + sh * 34; d.rectangle([x + 8, y + 24, x + 248, y + 27], fill=(150, 140, 122)); a = x + 12
                while a < x + 236:
                    w, h = r.randrange(5, 17), r.randrange(9, 23)
                    if kind == 'light': d.ellipse([a, y + 24 - h, a + w, y + 24 - h + w], fill=r.choice([(250, 224, 160), (244, 206, 130), (252, 240, 210), (206, 190, 226), (182, 150, 100)])); d.line([(a + w // 2, y + 24 - h + w), (a + w // 2, y + 24)], fill=(120, 104, 80))
                    else: d.rectangle([a, y + 24 - h, a + w, y + 24], fill=r.choice([(190, 106, 60), (70, 104, 150), (190, 186, 172), (150, 60, 52), (200, 174, 76), (110, 114, 118), (84, 88, 92), (160, 156, 146)]))
                    a += w + r.randrange(1, 5)
        d.rectangle([x, 0, x + 7, 256], fill=(190, 186, 172))
    d.rectangle([0, 0, 1536, 70], fill=(118, 114, 106)); T['shop'] = (im, (36, 4), 0)
    im = Image.new('RGB', (768, 480), (150, 148, 142)); d = ImageDraw.Draw(im)      # 3층(데크 가게) + 4층 창: 12 × 7.5m
    for i in range(3): x = i * 256; glass(d, x + 12, 268, x + 244, 476, 3, 1, (70, 74, 78), 5, r.choice([(120, 118, 100), (104, 122, 126), (150, 130, 92)])); d.rectangle([x + 12, 222, x + 244, 262], fill=r.choice([(232, 230, 222), (58, 74, 94), (212, 208, 196)])); win(d, x + 20, 60, x + 236, 150, 4, (210, 210, 204)); ac(d, x + 60, 168)
    d.rectangle([0, 0, 768, 16], fill=(178, 174, 162)); T['f34'] = (im, (12, 7.5), 0)
    # 바닥·지붕
    T['conc'] = (new(256, 256, (176, 172, 160), 6, 12), (6, 6), 0); T['creamc'] = (new(256, 256, (212, 204, 172), 6, 14), (6, 6), 0); T['wmet'] = (grid(new(256, 256, (226, 228, 226), 2, 3), 64, 300, (196, 199, 198), 2), (6, 6), 0)
    T['deckp'] = (grid(new(384, 384, (168, 164, 154), 6, 6), 48, 24, (142, 138, 130), 1, True), (6, 6), 0); T['wood'] = (grid(new(256, 256, (132, 104, 78), 8, 8), 300, 16, (96, 74, 56), 2), (3.2, 3.2), 0); T['steel'] = (grid(new(256, 256, (74, 76, 82), 3, 3), 16, 300, (60, 62, 67), 2), (4, 4), 0)
    T['plz'] = (grid(new(384, 384, (202, 196, 186), 5, 5), 96, 32, (176, 170, 160), 1, True), (6, 6), 0); T['pav'] = (grid(new(384, 384, (152, 148, 144), 9, 6), 32, 16, (126, 122, 118), 1, True), (4.8, 4.8), 0)
    T['rfG'] = (new(256, 256, (92, 138, 116), 5, 9), (12, 12), 0); T['rfW'] = (grid(new(256, 256, (226, 228, 226), 3, 5), 128, 128, (206, 208, 206)), (12, 12), 0); T['rfC'] = (new(256, 256, (164, 158, 148), 6, 12), (12, 12), 0); T['dirt'] = (new(256, 256, (196, 172, 138), 6, 12), (14, 14), 0)
    # 옆 골목 건물 벽: 8m × 3.3m 한 층, 다섯 가지
    for k, c, j in (('h0', (146, 84, 68), 1), ('h1', (210, 204, 190), 0), ('h2', (176, 172, 162), 0), ('h3', (118, 70, 60), 1), ('h4', (224, 220, 210), 0)):
        im = brick(512, 211, c, tuple(int(v * .8) for v in c)) if j else grid(new(512, 211, c, 5, 8), 64, 53, tuple(int(v * .92) for v in c)); d = ImageDraw.Draw(im); [win(d, x + 24, 50, x + 148, 138, 3) for x in (0, 170, 340)]; d.rectangle([0, 0, 512, 8], fill=tuple(int(v * .82) for v in c)); T[k] = (im, (8, 3.3), 0)
    im = grid(new(512, 384, (206, 208, 208), 2, 3), 64, 400, (186, 188, 189)); d = ImageDraw.Draw(im)      # 새 고층 주거(힐스테이트·푸르지오)
    for j in (0, 1, 2): [glass(d, x + 14, j * 128 + 24, x + 92, j * 128 + 104, 2, 1, (236, 238, 238), 3, random.choice(sky)) for x in (0, 128, 256, 384)]
    T['twr'] = (im, (12, 9), 0)
    def al(w, h): im = Image.new('RGBA', (w, h), (120, 122, 126, 0)); return im, ImageDraw.Draw(im)
    for k, c in (('railD', (64, 66, 72, 255)), ('railW', (208, 210, 208, 255))):
        im, d = al(256, 128); [d.rectangle([x, 8, x + 5, 128], fill=c) for x in range(4, 256, 21)]; d.rectangle([0, 0, 256, 11], fill=c); d.rectangle([0, 114, 256, 121], fill=c); T[k] = (im, (2.2, 1.1), 1)
    im, d = al(512, 256); c = (62, 64, 70, 255); [d.line([(x, 256), (x + s, 0)], fill=c, width=17) for x, s in ((20, 62), (150, 0), (262, -50), (330, 74), (486, -36))]; d.rectangle([0, 0, 512, 24], fill=c); d.rectangle([0, 232, 512, 256], fill=c); [d.rectangle([x, 148, x + 3, 240], fill=c) for x in range(0, 512, 14)]; d.rectangle([0, 146, 512, 152], fill=c); T['truss'] = (im, (6.4, 3.2), 1)      # 비스듬한 기둥 난간
    im = Image.new('RGBA', (256, 256), (176, 212, 222, 90)); d = ImageDraw.Draw(im); [d.rectangle([x, 0, x + 12, 256], fill=(96, 116, 128, 255)) for x in (0, 244)]; [d.rectangle([0, y, 256, y + 10], fill=(96, 116, 128, 255)) for y in (0, 123)]; T['elev'] = (im, (2.4, 4), 2)
    return T
# ── 간판 ── 이름: (글자, 글자색, 바탕색(None = 투명), 가로 m, 세로 m, 묶음, 글꼴)
W_, K_, Y_, B_, R_ = '#ffffff', '#1c1c1e', '#ffd93a', '#20489c', '#c9302c'
SG = {'tower': ('세운상가', '#f4efe0', '#4b4636', 2.6, 9.6, '세운상가', BK), 'maker': ('Makercity Sewoon', W_, None, 17, 1.7, '세운상가', BD), 'sroof': ('세운전자상가', '#3a3a3c', None, 12, 1.9, '세운상가', BK), 'plaza': ('다시세운광장', W_, '#55504a', 5, 1.0, '세운상가', BD), 'park': ('세운상가 공영주차장', W_, '#2a8f58', 7.5, 1.0, '세운상가', BK), 'ent': ('세운상가입구', Y_, B_, .95, 4.2, '세운상가', BK), 'roofd': ('서울옥상', W_, '#3b3c40', 4.2, 1.0, '세운상가', BD),
      'cg': ('청계상가', '#33363a', '#ece8dc', 9, 1.6, '청계·대림상가', BK), 'dl': ('대림상가', '#33363a', '#ece8dc', 9, 1.6, '청계·대림상가', BK), 'burim': ('부림산업', '#1d4fa0', Y_, 7, 1.5, '청계·대림상가', BK), 'academy': ('아카데미조명', W_, R_, 5.6, 1.0, '청계·대림상가', BK), 'oz': ('OZ LED 오즈 엘이디', W_, K_, 5.6, 1.0, '청계·대림상가', BK),
      'sp': ('삼풍넥서스', '#f2f4f5', None, 8, 1.5, '삼풍상가', BD), 'scb': ('SC제일은행', W_, '#1b7f5c', 8, 1.3, '삼풍상가', BK), 'yumi': ('유미상패', W_, '#4b34a8', 3, .9, '삼풍상가', BK), 'yak': ('약국', W_, '#3a3f78', 3, .9, '삼풍상가', BK), 'sb': ('삼풍상가', W_, '#4b5157', 4.2, .9, '삼풍상가', BK),
      'pjm': ('PJ', W_, None, 3.4, 3.4, '호텔 PJ', SE), 'pjt': ('HOTEL PJ', W_, None, 6.6, 1.1, '호텔 PJ', BD), 'pjb': ('Muse Hall', '#d86f9a', '#f8d9e6', 9, 11, '호텔 PJ', SE), 'pjn': ('HOTEL PJ', '#3c4246', None, 12, 2, '호텔 PJ', BD), 'bobae': ('보배반점', W_, '#26211f', 4.5, 1.0, '호텔 PJ', BK), 'ppk': ('P  >>>', W_, '#4b3a86', 1.6, 1.8, '호텔 PJ', BK), 'pizza': ('피자헛', R_, '#2a2726', 4.2, 1.0, '호텔 PJ', BK),
      'ihs': ('인현상가', W_, '#1f5b9c', 9, 1.4, '인현·진양상가', BK), 'sin': ('신성아파트', '#2b66a8', '#f1ead2', 9, 1.5, '인현·진양상가', BK), 'ibk': ('IBK기업은행', W_, '#1b4ea0', 13, 1.5, '인현·진양상가', BK), 'dp': ('DPLINE', K_, '#efeee8', 6, 1.3, '인현·진양상가', BK), 'ads': ('ADSLAND', '#1c55a8', '#efeee8', 6, 1.3, '인현·진양상가', BK), 'golf': ('원스크린골프', '#4a9a3c', '#f3f3ee', 6, 1.3, '인현·진양상가', BK), 'jy': ('귀금속·보석·시계 도매상가', W_, '#1f8a86', 15, 1.6, '인현·진양상가', BK), 'jyp': ('진양프라자', W_, '#1f8a86', 9, 1.5, '인현·진양상가', BK), 'flower': ('꽃 도매상가 3층', W_, '#a8447c', 7, 1.2, '인현·진양상가', BK), 'room': ('원룸텔 고시원', W_, '#253a72', 1.2, 3.2, '인현·진양상가', BK),
      's1': ('COFFEE', '#f2ead6', '#303338', 4.2, .95, '골목 가게', BD), 's2': ('영진전업사', '#2a3b8c', Y_, 5, 1, '골목 가게', BK), 's3': ('CCTV 음향기기', Y_, '#2c49a4', 5, 1, '골목 가게', BK), 's4': ('당구재료총판', R_, '#e9e4da', 5, 1, '골목 가게', BK), 's5': ('SEWOON GUKBAP', K_, '#e8e6e0', 5, .95, '골목 가게', BD), 's6': ('고운상사 공구', '#e33a8c', '#fff46a', 4.4, 1, '골목 가게', BK), 's7': ('산수갑산', W_, '#2c3444', 4, 1, '골목 가게', BK), 's8': ('성원식당', W_, '#b32a30', 4.2, 1, '골목 가게', BK), 's9': ('대동문구', '#e8b54a', '#25272b', 4.2, .95, '골목 가게', BK), 's10': ('XX COFFEE MAKER', '#f4d9c8', '#b02c38', 5, .95, '골목 가게', BD), 's11': ('송월타월', K_, '#eeeae0', 4, .95, '골목 가게', BK), 's12': ('황평집 닭곰탕', W_, '#c2402c', 5, 1, '골목 가게', BK), 's13': ('금·은·보석·시계', W_, '#1c2f78', 5.4, 1, '골목 가게', BK), 's14': ('삼흥문화인쇄사', W_, '#2a66b4', 5.4, 1, '골목 가게', BK), 's15': ('동산전기', W_, '#d8742a', 4.2, .95, '골목 가게', BK), 's16': ('명함·스티커', Y_, '#1c7f6e', 4.2, .95, '골목 가게', BK), 's17': ('종로계림 닭도리탕', W_, '#a4301f', 5.6, 1, '골목 가게', BK), 's18': ('인현시장', W_, '#2f7f46', 5, 1.1, '골목 가게', BK), 'kukdo': ('호텔국도', W_, '#2c3a56', 6, 1.4, '골목 가게', BK), 'hill': ('HILLSTATE', W_, None, 9, 1.6, '골목 가게', BD), 'pru': ('세운푸르지오 헤리시티', '#3d4a42', None, 11, 1.4, '골목 가게', BD), 'post': ('우체국', W_, '#d2332c', 1.3, 3.6, '골목 가게', BK)}
FIXED = set()
_b.SG = SG
def sign_img(k, w, h):
    t, fg, bg, _, _, _, f = SG[k]
    if h <= w * 1.3 or ' ' in t and len(t) < 8 or k == 'pjb': return _b.sign_img(k, w, h)
    im = Image.new('RGBA', (w, h), bg or (fg + '00')); d = ImageDraw.Draw(im); L = list(t.replace(' ', '')); s = min(w * .8, h * .92 / len(L) / 1.06); F = font(f, s); y = h / 2 - s * 1.06 * (len(L) - 1) / 2      # 세로 간판은 한 글자씩
    for c in L: d.text((w / 2, y), c, font=F, fill=fg, anchor='mm'); y += s * 1.06
    return im
def atlas(P=1024):
    pg, C, x, y, rh = [Image.new('RGBA', (P, P), (255, 255, 255, 0))], {}, 4, 4, 0
    def sz(k): w, h = SG[k][3:5]; q = min(64, 1010 / w, 400 / h); return int(w * q), int(h * q)
    for k in sorted(SG, key=lambda k: -sz(k)[1]):
        w, h = sz(k)
        if x + w > P - 4: x = 4; y += rh + 6; rh = 0
        if y + h > P - 4: pg.append(Image.new('RGBA', (P, P), (255, 255, 255, 0))); x = y = 4; rh = 0
        pg[-1].paste(sign_img(k, w, h), (x, y)); C[k] = (len(pg) - 1, x, y, w, h); x += w + 6; rh = max(rh, h)
    return pg, C
if __name__ == '__main__':
    W = Image.new('RGB', (1700, 1500), (90, 90, 90)); x = y = h = 0
    for k, (im, _, a) in tex().items():
        q = im.copy(); q.thumbnail((330, 330))
        if x + q.width > 1700: x = 0; y += h + 4; h = 0
        W.paste(q.convert('RGB'), (x, y), q if a else None); x += q.width + 4; h = max(h, q.height)
    W.save('/home/claude/sw/tex.png'); pg, C = atlas(); print(len(pg), 'pages', len(C)); q = Image.new('RGB', (1024 * len(pg), 1024), (120, 120, 130)); [q.paste(p, (1024 * i, 0), p) for i, p in enumerate(pg)]; q.save('/home/claude/sw/signs.png')

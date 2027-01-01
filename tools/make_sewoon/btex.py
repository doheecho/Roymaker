# 무늬·창호·가게·간판 그림. 사용자 거리뷰(2025.10~2026.09)와 공개 사진(세운상가 남면, CC0, 2026.11)을 보고 그렸다.
# 회사 로고 도안은 그리지 않는다(글자 간판만) → sewoon_sign_editor.html에서 이미지로 넣는다
import numpy as np, random, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FD = os.environ.get('SEWOON_FONTS', '/home/claude/fonts'); _N = '/usr/share/fonts/opentype/noto/'
def _f(*n):
    for q in n:
        for d in (FD, _N, '/usr/share/fonts/truetype/noto'):
            if os.path.exists(f'{d}/{q}'): return f'{d}/{q}'
    raise SystemExit('글꼴 없음: ' + n[0])
HAN, DO, JUA, GUGI, MYEONG, BRUSH, DOKDO, SONG, BAGEL, GOTH, YEON, PAC, CINZ, ARCH = (_f(q) for q in ('BlackHanSans-Regular.ttf', 'DoHyeon-Regular.ttf', 'Jua-Regular.ttf', 'Gugi-Regular.ttf', 'NanumMyeongjo-ExtraBold.ttf', 'NanumBrushScript-Regular.ttf', 'EastSeaDokdo-Regular.ttf', 'SongMyung-Regular.ttf', 'BagelFatOne-Regular.ttf', 'NanumGothic-ExtraBold.ttf', 'YeonSung-Regular.ttf', 'Pacifico-Regular.ttf', 'Cinzel%5Bwght%5D.ttf', 'ArchivoBlack-Regular.ttf'))
BK, BD = _f('NotoSansCJK-Black.ttc'), _f('NotoSansCJK-Bold.ttc'); _fc = {}
def font(f, s): s = max(6, int(s)); return _fc.setdefault((f, s), ImageFont.truetype(f, s, index=1 if f in (BK, BD) else 0))
rg = np.random.default_rng(5); R = random.Random(5); H2 = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(c, str) else c; mul = lambda c, k: tuple(max(0, min(255, int(v * k))) for v in H2(c))
def wrapblur(a, r): n = a.shape[0]; b = np.tile(a, (3, 3)); b = np.asarray(Image.fromarray(np.uint8(np.clip(b, 0, 255))).filter(ImageFilter.GaussianBlur(r)), float); h, w = a.shape; return b[h:2 * h, w:2 * w]
def cloud(h, w, r): a = wrapblur(rg.random((h, w)) * 255, r); return (a - a.mean()) / (a.std() + 1e-6)
def base(w, h, c, fine=3, big=5, streak=0):              # 이어 붙는 낡은 벽: 잔 알갱이 + 큰 얼룩 + 세로 물때
    a = np.array(H2(c), float)[None, None] + (rg.normal(0, fine, (h, w)) + cloud(h, w, 60) * big * .6 + cloud(h, w, 9) * big * .4)[..., None]
    if streak:
        s = wrapblur((rg.random((h, w)) > .99978) * 255. * rg.uniform(.3, 1, (h, w)), 1.8) + .5 * wrapblur((rg.random((h, w)) > .9999) * 255., 5.0) * 4; k = np.exp(-np.arange(h) / (h * .1)); F = np.fft.rfft(s, axis=0) * np.fft.rfft(k)[:, None]; t = np.fft.irfft(F, h, axis=0); t = t / (t.max() + 1e-6); a -= (np.clip(t * 1.6, 0, 1) * streak)[..., None] * np.array((1, 1.02, 1.08))
    return Image.fromarray(np.uint8(np.clip(a, 0, 255)))
def joints(im, gx, gy, dark=.8, w=1, hi=True):
    d = ImageDraw.Draw(im); W, H = im.size; px = im.resize((1, 1)).getpixel((0, 0))[:3]
    if gx: [(d.rectangle([x, 0, x + w - 1, H], fill=mul(px, dark)), hi and d.line([(x + w, 0), (x + w, H)], fill=mul(px, 1.06))) for x in np.arange(0, W, gx).astype(int)]
    if gy: [(d.rectangle([0, y, W, y + w - 1], fill=mul(px, dark)), hi and d.line([(0, y + w), (W, y + w)], fill=mul(px, 1.06))) for y in np.arange(0, H, gy).astype(int)]
    return im
def brick(w, h, c, mortar, nx, ny, var=.16):             # 벽돌 한 장마다 색이 다르다
    im = Image.new('RGB', (w, h), H2(mortar)); d = ImageDraw.Draw(im); bw, bh = w / nx, h / ny
    for j in range(ny):
        for i in range(-1, nx + 1): x = (i + .5 * (j % 2)) * bw; k = 1 + R.uniform(-var, var); d.rectangle([x + 1, j * bh + 1, x + bw - 1, (j + 1) * bh - 1], fill=mul(c, k)) if i >= 0 or j % 2 else None
    a = np.asarray(im, float) + rg.normal(0, 4, (h, w, 1)) + cloud(h, w, 20)[..., None] * 4; return Image.fromarray(np.uint8(np.clip(a, 0, 255)))
def rockface(w, h, c, rows):                             # 쪼갠 돌(PJ): 빛 받은 요철 + 가로 줄눈
    z = cloud(h, w, 9) * 1.2 + cloud(h, w, 3.5) * .8 + cloud(h, w, 1.4) * .35; g = (np.roll(z, 1, 0) - np.roll(z, -1, 0)) * 15 + (np.roll(z, 1, 1) - np.roll(z, -1, 1)) * 9
    a = np.array(H2(c), float)[None, None] + (g + cloud(h, w, 30) * 4)[..., None]; im = Image.fromarray(np.uint8(np.clip(a, 20, 235))); d = ImageDraw.Draw(im)
    for j in range(rows): y = int(j * h / rows); d.rectangle([0, y, w, y + 2], fill=mul(c, .5)); d.line([(0, y + 3), (w, y + 3)], fill=mul(c, 1.25)); x = int(((j * .37) % 1) * w); d.rectangle([x, y, x + 2, y + h / rows], fill=mul(c, .55))
    return im
# ── 창호 그림 모음 ── WIN[이름] = [(x, y, w, h) …]  한 장에 여러 벌
WP, WH = 2048, 3072; WIN = {}; _wi = Image.new('RGB', (WP, WH), (60, 66, 70)); _wx = [4, 4, 0]
def _put(k, im):
    w, h = im.size
    if _wx[0] + w + 8 > WP: _wx[0] = 4; _wx[1] += _wx[2] + 8; _wx[2] = 0
    x, y = _wx[0], _wx[1]; assert y + h + 4 <= WH, '창호 그림 자리 모자람 ' + k
    _wi.paste(im.resize((w + 8, h + 8)), (x - 4, y - 4)); _wi.paste(im, (x, y)); WIN.setdefault(k, []).append((x, y, w, h)); _wx[0] += w + 8; _wx[2] = max(_wx[2], h)
SKY = [(128, 154, 168), (98, 126, 142), (72, 94, 106), (150, 172, 182), (54, 70, 80)]
def pane(d, x0, y0, x1, y1, tint=None, room=None):        # 유리 한 장: 하늘 비침 + 안쪽(커튼·블라인드·어둠·살림)
    c = H2(tint) if tint else R.choice(SKY); n = max(1, int(y1 - y0))
    for j in range(n): d.line([(x0, y0 + j), (x1, y0 + j)], fill=mul(c, 1.16 - .42 * j / n))
    w, h = x1 - x0, y1 - y0; room = room if room is not None else R.choice('ccbbdddpno')
    if room == 'c':                                      # 커튼
        q = mul(R.choice(['#d9d2c0', '#c8cfd2', '#b9a98e', '#dcdad4', '#a8b0a2']), .95); e = w * R.uniform(.35, 1)
        for i in range(int(e)): d.line([(x0 + i, y0 + 1), (x0 + i, y1 - h * .04)], fill=mul(q, .9 + .1 * np.sin(i * .55)))
    elif room == 'b':                                    # 블라인드
        q = R.choice([(214, 216, 212), (190, 196, 196), (204, 198, 182)]); e = h * R.uniform(.3, 1); [d.line([(x0 + 1, y0 + i), (x1 - 1, y0 + i)], fill=mul(q, .84 if i % 4 == 3 else 1)) for i in range(int(e))]
    elif room == 'd': d.rectangle([x0, y0 + h * .18, x1, y1], fill=mul(c, .42))
    elif room == 'p':                                    # 포장지·상자·서류
        d.rectangle([x0, y0 + h * .1, x1, y1], fill=mul(c, .5))
        for _ in range(5): a = R.uniform(x0, x1 - w * .3); b = R.uniform(.45, .8); d.rectangle([a, y0 + h * b, a + w * .28, y1 - 2], fill=mul(R.choice(['#a8845a', '#cfc8ba', '#5a6f86', '#8a5046']), .8))
    if room in 'dnp' and w > 30:                         # 비스듬한 옅은 반사
        im = d._image; bx = [int(v) for v in (x0, y0, x1, y1)]; q = im.crop(bx); m = Image.new('L', q.size, 0); ImageDraw.Draw(m).polygon([(q.width * .1, q.height), (q.width * .38, q.height), (q.width * .86, 0), (q.width * .58, 0)], fill=38); q.paste(Image.new('RGB', q.size, mul(c, 1.5)), (0, 0), m); im.paste(q, bx[:2])
def sash(w, h, n, fr, fw, tint=None, track=True, trans=0, room=None):      # 미닫이 n짝: 바깥틀 + 겹친 짝 + 레일. trans = 위 고정창 높이 비율
    im = Image.new('RGB', (w, h), H2(fr)); d = ImageDraw.Draw(im); y0 = int(h * trans)
    if trans: m = max(1, n // 2); [pane(d, fw + i * (w - fw) / m, fw, (i + 1) * (w - fw) / m - 1, y0 - fw * .5, tint, 'n') for i in range(m)]
    for i in range(n):
        a, b = fw + i * (w - 2 * fw) / n, fw + (i + 1) * (w - 2 * fw) / n; q = fw * (.62 if i % 2 else .8); k = .88 if i % 2 else 1.0; d.rectangle([a, y0 + fw, b, h - fw], fill=mul(fr, k)); pane(d, a + q, y0 + fw + q, b - q, h - fw - q, tint, room); d.rectangle([a + q, y0 + fw + q, b - q, h - fw - q], outline=mul(fr, .5)); d.line([(a, y0 + fw), (a, h - fw)], fill=mul(fr, .55))
    d.rectangle([0, 0, w - 1, h - 1], outline=mul(fr, .6)); track and [d.line([(fw, h - fw * .5 + i), (w - fw, h - fw * .5 + i)], fill=mul(fr, .7)) for i in (0, 2)]; return im
def curtain(w, h, nx, ny, fr, fw, tint, rooms='ndnbn'):
    im = Image.new('RGB', (w, h), H2(fr)); d = ImageDraw.Draw(im)
    for i in range(nx):
        for j in range(ny): x0, y0 = i * w / nx, j * h / ny; pane(d, x0 + fw * .6, y0 + fw * .6, x0 + w / nx - fw * .6, y0 + h / ny - fw * .6, mul(tint, R.uniform(.82, 1.14)), R.choice(rooms))
    [d.line([(i * w / nx - 1, 0), (i * w / nx - 1, h)], fill=mul(fr, 1.35)) for i in range(nx)]; return im
def build_windows():
    for _ in range(8): _put('w2', sash(200, 160, 2, '#e4e6e4', 9))                        # 흰 2짝
    for _ in range(4): _put('w2g', sash(200, 160, 2, '#e4e6e4', 9, '#6fa39c'))               # 흰 틀 + 청록 유리
    for _ in range(5): _put('d2', sash(200, 160, 2, '#4a4e50', 9))                         # 짙은 틀
    for _ in range(4): _put('al4', sash(430, 150, 4, '#c6cbcd', 8))                         # 알루미늄 4짝 띠창
    for _ in range(4): _put('w4', sash(430, 150, 4, '#e8eae8', 9))
    for _ in range(3): _put('t4', sash(430, 190, 4, '#9fb3b4', 9, '#4f9a98', trans=.3, room='b'))      # 대림 5층 청록
    for _ in range(3): _put('b4', sash(430, 190, 4, '#8fa3b0', 8, '#5f93b4', trans=.28))      # 인현 4·5층 푸른 띠창
    for _ in range(2): _put('big', sash(430, 210, 3, '#dfe4e4', 9, '#9cc2bd', room='b'))       # 진양 5층 큰 창
    for _ in range(3): _put('small', sash(110, 120, 2, '#b9beb9', 7))
    for _ in range(3):                                   # PJ 옆면 세로 3단 창
        im = Image.new('RGB', (110, 300), (122, 132, 136)); d = ImageDraw.Draw(im); pane(d, 9, 9, 101, 170, '#c9cfcb', 'b'); pane(d, 9, 182, 101, 240, '#3f6f7c', 'n'); pane(d, 9, 252, 101, 291, '#4f8792', 'n'); _put('pjv', im)
    for _ in range(3): _put('samp', sash(210, 250, 2, '#d5dbe0', 12, '#5d8aa4', trans=.32, room=R.choice('dnb')))      # 삼풍 상자창
    for _ in range(3): _put('pjc', curtain(384, 400, 3, 3, '#3b474b', 6, '#6d9fa6', 'nnndb'))
    for _ in range(3): _put('sky', curtain(400, 300, 3, 2, '#e2e7ea', 6, '#86a9c4', 'nnndn'))      # 세운 앞면 유리
    for _ in range(3): _put('hot', curtain(430, 150, 5, 1, '#eef1f1', 7, '#63aeb2', 'cbnn'))       # PJ 객실 청록 띠
    for _ in range(3): _put('dark', curtain(400, 260, 3, 2, '#33393c', 7, '#3a4a50', 'dddn'))
    for _ in range(3): _put('ofc', sash(300, 150, 3, '#70777a', 8, '#8fa5ac', room=R.choice('bdb')))
    _put('door', sash(120, 240, 1, '#585d60', 12, '#55666a', False, 0, 'd')); _put('doorg', sash(220, 260, 2, '#8a6a4a', 12, '#50605f', False, 0, 'd'))
    return _wi
# ── 가게 안 ── SHOP[종류] = (x, y, w, h). 한 칸 6m × 3m
SP = 2048; SHOP = {}; _si = Image.new('RGB', (SP, SP), (40, 40, 42)); _sn = [0]
def shopimg(kind):
    W, H = 680, 332; im = Image.new('RGB', (W, H), (52, 50, 48)); d = ImageDraw.Draw(im); r = random.Random(hash(kind) % 999 if False else sum(map(ord, kind)) * 7)
    def shelves(cols, rows, lo, hi, x0=8, x1=W - 8, bg=(58, 54, 50), y0=34, glow=0):
        d.rectangle([x0, y0, x1, H], fill=bg); g = (H - y0 - 10) / rows
        for j in range(rows):
            y = y0 + (j + 1) * g; d.rectangle([x0, y, x1, y + 3], fill=mul(bg, 2.0)); a = x0 + 3
            while a < x1 - 6:
                w, h = r.uniform(lo, hi), r.uniform(g * .4, g * .9); c = r.choice(cols); b = min(a + w, x1 - 2)
                if glow: d.ellipse([a, y - h, b, y - h + (b - a)], fill=mul(c, .75)); d.ellipse([a + 2, y - h + 2, b - 2, y - h + (b - a) - 2], fill=H2(c))
                else: d.rectangle([a, y - h, b, y - 1], fill=H2(c)); d.line([(a, y - h), (b, y - h)], fill=mul(c, 1.3)); h > 12 and w > 9 and d.rectangle([a + 2, y - h * .65, b - 2, y - h * .4], fill=mul(c, 1.6))
                a = b + r.uniform(1, 4)
    def tubes(n=4): [d.rectangle([40 + i * (W - 60) / n, 12, 40 + i * (W - 60) / n + 90, 18], fill=(255, 255, 250)) for i in range(n)]
    def counter(c, y=250): d.rectangle([30, y, W - 200, H], fill=H2(c)); d.rectangle([30, y, W - 200, y + 6], fill=mul(c, 1.4))
    def frame(c, n, fw=8):
        [d.rectangle([i * W / n - fw / 2, 0, i * W / n + fw / 2, H], fill=H2(c)) for i in range(n + 1)]; d.rectangle([0, 0, W, fw], fill=H2(c)); d.rectangle([0, H - fw * 2, W, H], fill=mul(c, .8))
    LT = ['#ffe2a0', '#ffd27a', '#fff2cf', '#ffc65e', '#f6e9ff', '#e8f4ff']; TL = ['#d8692c', '#c9a92e', '#3e6ea6', '#b9b4a8', '#8d3a30', '#50565a', '#e0dccf', '#2f4f3c', '#e5b93c']; EL = ['#1f2226', '#d7d9da', '#4b5054', '#2d4f86', '#b43a32', '#e7e4da', '#7b8084']; PR = ['#ece9df', '#d8c7a2', '#c73a3a', '#2f62a8', '#e0b43a', '#4a8a58', '#f2f0ea', '#8a5a9a']
    if kind == 'lamp':
        shelves(LT, 4, 9, 24, bg=(74, 58, 38), glow=1)
        for _ in range(26): x = r.uniform(20, W - 20); y = r.uniform(30, 120); q = r.uniform(7, 17); d.line([(x, 0), (x, y)], fill=(40, 34, 28)); d.ellipse([x - q, y, x + q, y + q * 1.7], fill=H2(r.choice(LT))); d.ellipse([x - q * .5, y + 3, x + q * .2, y + q], fill=(255, 255, 240))
    elif kind == 'tool': shelves(TL, 6, 8, 30, bg=(66, 64, 60)); tubes(); [d.rectangle([x, H - 78, x + 74, H - 4], fill=mul(r.choice(['#d8692c', '#2f5f9c', '#d8692c']), 1), outline=(40, 30, 20)) for x in range(20, W - 90, 92)]
    elif kind == 'elec': shelves(EL, 6, 10, 38, bg=(70, 72, 76)); tubes(); [d.rectangle([x, 200, x + 70, 244], fill=(24, 26, 30), outline=(190, 190, 190)) for x in range(60, W - 90, 130)]
    elif kind == 'led': d.rectangle([0, 0, W, H], fill=(22, 22, 30)); [d.ellipse([x - q, y - q, x + q, y + q], outline=H2(c), width=4) for x, y, q, c in ((120, 120, 46, '#b48cff'), (250, 90, 30, '#ffffff'), (360, 150, 54, '#7cf0ff'), (520, 110, 40, '#ff7ad0'), (610, 200, 30, '#ffe27a'))]; [d.rectangle([30 + i * 160, 240, 150 + i * 160, 316], outline=H2(c), width=5) for i, c in enumerate(('#ffffff', '#c6a0ff', '#88ccff', '#ff9ad8'))]
    elif kind == 'print': d.rectangle([0, 0, W, H], fill=(196, 196, 190)); tubes(5); shelves(PR, 4, 14, 44, 20, 330, (150, 148, 142)); d.rectangle([370, 170, 640, 318], fill=(226, 228, 226)); d.rectangle([370, 170, 640, 200], fill=(60, 86, 120)); [d.rectangle([400 + i * 50, 120, 440 + i * 50, 170], fill=H2(r.choice(PR))) for i in range(4)]
    elif kind == 'box': d.rectangle([0, 0, W, H], fill=(208, 214, 206)); shelves(['#b99a68', '#1d4f86', '#1b1b1f', '#c8433a', '#e8e2d2', '#7a5a3a', '#3f8a5c', '#d9cdb0'], 5, 22, 62, bg=(218, 222, 214)); tubes(5)
    elif kind == 'flower':
        d.rectangle([0, 0, W, H], fill=(64, 78, 60)); tubes()
        for _ in range(420): x, y = r.uniform(0, W), r.uniform(80, H - 30); q = r.uniform(4, 10); d.ellipse([x - q, y - q, x + q, y + q], fill=H2(r.choice(['#e86a8a', '#f4c4d2', '#ffffff', '#f2c14a', '#c83a50', '#5f9a4c', '#4a7f3e', '#3f6f38', '#b48ad0'])))
        [d.rectangle([x, H - 46, x + 40, H], fill=(120, 126, 130)) for x in range(10, W, 58)]
    elif kind == 'jewel': d.rectangle([0, 0, W, H], fill=(236, 228, 206)); tubes(6); [(d.rectangle([x, 150, x + 100, 300], fill=(250, 250, 246), outline=(150, 130, 90)), [d.ellipse([x + 8 + i * 15, 168 + j * 26, x + 17 + i * 15, 177 + j * 26], fill=H2(r.choice(['#d9b04a', '#e8e8ea', '#b8862a']))) for i in range(6) for j in range(4)]) for x in range(20, W - 90, 130)]; d.rectangle([0, 40, W, 120], fill=(196, 170, 120)); [d.ellipse([x, 52, x + 56, 108], fill=(246, 244, 236), outline=(90, 70, 40), width=3) for x in range(30, W - 50, 82)]
    elif kind == 'food': d.rectangle([0, 0, W, H], fill=(128, 92, 62)); [d.rectangle([30 + i * 160, 40, 150 + i * 160, 130], fill=H2(c)) for i, c in enumerate(('#e9dfc4', '#b43a2c', '#e9dfc4', '#3a5a44'))]; [(d.rectangle([x, 220, x + 96, 230], fill=(206, 170, 120)), d.rectangle([x + 44, 230, x + 52, 310], fill=(60, 50, 40))) for x in range(30, W, 130)]; tubes(3)
    elif kind == 'cafe': d.rectangle([0, 0, W, H], fill=(54, 46, 42)); [(d.ellipse([x, 34, x + 30, 64], fill=(255, 220, 150)), d.line([(x + 15, 0), (x + 15, 34)], fill=(20, 18, 18), width=2)) for x in range(50, W, 110)]; d.rectangle([20, 200, 360, 320], fill=(150, 112, 78)); d.rectangle([20, 196, 360, 206], fill=(224, 214, 196)); [d.rectangle([420 + i * 80, 210, 470 + i * 80, 216], fill=(190, 150, 110)) for i in range(3)]; d.rectangle([40, 90, 330, 150], fill=(28, 30, 30)); [d.line([(52, 100 + i * 11), (300 - i * 20, 100 + i * 11)], fill=(214, 210, 200), width=2) for i in range(4)]
    elif kind == 'real': d.rectangle([0, 0, W, H], fill=(30, 60, 122)); [d.rectangle([16 + i * 54, 22 + j * 58, 60 + i * 54, 70 + j * 58], fill=(244, 246, 246), outline=(140, 160, 190)) for i in range(12) for j in range(4)]; d.rectangle([0, 256, W, H], fill=(250, 214, 40))
    elif kind == 'bank': curt = curtain(W, H, 5, 1, '#d8d6cc', 14, '#a9bcc0', 'bbn'); im.paste(curt, (0, 0)); d = ImageDraw.Draw(im); [d.rectangle([40 + i * 272, 90, 170 + i * 272, 280], fill=(222, 234, 246)) for i in range(2)]; [d.ellipse([60 + i * 272, 150, 150 + i * 272, 240], fill=(104, 138, 206)) for i in range(2)]
    elif kind == 'shut': d.rectangle([0, 0, W, H], fill=(178, 182, 180)); [(d.line([(0, y), (W, y)], fill=(132, 137, 136), width=2), d.line([(0, y + 3), (W, y + 3)], fill=(206, 210, 208))) for y in range(0, H, 13)]; [d.rectangle([x, 0, x + 12, H], fill=(112, 116, 116)) for x in (0, W // 2 - 6, W - 12)]
    elif kind == 'vape': d.rectangle([0, 0, W, H], fill=(214, 236, 238)); [d.rectangle([20 + i * 46, 30, 56 + i * 46, 130], fill=(196, 226, 230), outline=(120, 190, 200)) for i in range(14)]; [d.rectangle([8 + i * 13, 190 + j * 62, 18 + i * 13, 236 + j * 62], fill=H2(r.choice(['#e05a4a', '#f2c33a', '#4ab06a', '#3a8ad0', '#b05ac0', '#ffffff']))) for i in range(51) for j in range(2)]
    elif kind == 'glass': im.paste(curtain(W, H, 5, 1, '#6c5040', 10, '#5b6a66', 'dnd'), (0, 0)); d = ImageDraw.Draw(im)
    elif kind == 'lobby': im.paste(curtain(W, H, 6, 2, '#2f3437', 9, '#4a5d62', 'ddn'), (0, 0)); d = ImageDraw.Draw(im)
    elif kind == 'stairs': d.rectangle([0, 0, W, H], fill=(26, 26, 28)); [d.rectangle([150, H - 16 - i * 17, W - 150, H - 6 - i * 17], fill=(74 - i * 2,) * 3) for i in range(15)]
    if kind in ('food', 'cafe', 'jewel', 'flower', 'print'): frame({'food': '#7a5236', 'cafe': '#23262a', 'jewel': '#9a8a6a', 'flower': '#8a9a8c', 'print': '#8d9294'}[kind], 4)
    elif kind in ('box',): frame('#9fb39c', 7, 5)
    elif kind in ('lamp', 'led', 'vape', 'real'): frame({'lamp': '#9c8f78', 'led': '#2a2a30', 'vape': '#1f3a44', 'real': '#3a5a50'}[kind], 3, 7)
    if kind not in ('shut', 'real', 'bank', 'glass', 'lobby', 'stairs', 'led'):      # 안쪽이 깊어 보이게: 위는 등빛, 아래·가장자리는 그늘, 물건은 살짝 흐리게
        a = np.asarray(im.filter(ImageFilter.GaussianBlur(.9)), float); y = np.linspace(0, 1, H)[:, None, None]; x = np.abs(np.linspace(-1, 1, W))[None, :, None]; q = .96 - .34 * y - .16 * x ** 3; m = a.mean(2, keepdims=True); a = (m + (a - m) * .82) * q + np.random.default_rng(5).normal(0, 3, (H, W, 1)) + 5; im = Image.fromarray(np.uint8(np.clip(a, 0, 255)))
    return im
def build_shops():
    for k in ('lamp', 'tool', 'elec', 'led', 'print', 'box', 'flower', 'jewel', 'food', 'cafe', 'real', 'bank', 'shut', 'vape', 'glass', 'lobby', 'stairs'): i = _sn[0]; _sn[0] += 1; x, y = 2 + i % 3 * 682, 2 + i // 3 * 336; im = shopimg(k); _si.paste(im, (x, y)); SHOP[k] = (x, y, 680, 332)
    return _si
def tex():
    T = {}; A = lambda w, h: Image.new('RGBA', (w, h), (120, 122, 126, 0))
    T['win'] = (build_windows(), (1, 1), 0); T['shop'] = (build_shops(), (1, 1), 0)
    T['concW'] = (joints(base(1024, 1024, '#e4e2db', 2.5, 5, 44), 0, 128, .95, 2, False), (12, 12), 0); T['concG'] = (joints(base(1024, 1024, '#aeaca4', 3.5, 7, 34), 256, 0, .86, 2), (12, 12), 0); T['concC'] = (base(1024, 1024, '#dccfae', 2.5, 5, 34), (12, 12), 0); T['concB'] = (base(1024, 1024, '#c9b8a2', 4, 8, 52), (12, 12), 0); T['salmon'] = (base(1024, 1024, '#dcc2b2', 2.5, 4, 30), (12, 12), 0)
    T['beamC'] = (base(512, 512, '#cfc9ac', 4, 8, 20), (8, 8), 0); T['mint'] = (base(512, 512, '#b3d4b5', 2, 4, 16), (8, 8), 0); T['pink'] = (base(512, 512, '#a98a8c', 2, 5, 18), (8, 8), 0); T['spray'] = (Image.fromarray(np.uint8(np.clip(np.array((168, 158, 140.))[None, None] + ((np.roll(cloud(512, 512, 2), 1, 0) - cloud(512, 512, 2)) * 9)[..., None], 0, 255))), (4, 4), 0)
    T['tileW'] = (joints(base(1024, 1024, '#e9e9e5', 2, 3, 30), 51.2, 51.2, .84, 1, False), (9, 9), 0)
    T['brickO'] = (brick(1024, 512, '#a9634c', '#c3b5a4', 40, 40), (8, 4), 0); T['brickD'] = (brick(1024, 512, '#6a3c36', '#8b7a70', 40, 40), (8, 4), 0); T['brickB'] = (brick(1024, 512, '#8c5544', '#a09386', 40, 40), (8, 4), 0); T['brickW'] = (brick(1024, 512, '#dcdad2', '#bdb9ae', 32, 52, .05), (8, 4), 0)
    T['gran'] = (joints(base(1024, 1024, '#949ca6', 7, 3, 12), 256, 128, .72, 2), (6, 6), 0); T['rock'] = (rockface(1024, 1024, '#7d898e', 10), (6, 6), 0); T['rockS'] = (joints(base(512, 512, '#a7b1b4', 4, 3, 8), 256, 0, .8, 2), (4, 4), 0)
    T['alu'] = (joints(base(512, 512, '#c9ced2', 1.5, 3), 256, 0, .78, 2), (3, 3), 0); T['aluD'] = (joints(base(512, 512, '#6b6e76', 2, 3), 0, 0), (4, 4), 0); T['hotW'] = (joints(base(1024, 1024, '#e9ecec', 1.5, 2, 8), 128, 64, .86, 2), (12, 12), 0)
    im = base(512, 512, '#8a7868', 3, 6); d = ImageDraw.Draw(im); [(d.rectangle([0, y, 512, y + 7], fill=mul('#6d5a4c', .66)), d.rectangle([0, y + 8, 512, y + 10], fill=mul('#8a7868', 1.3))) for y in range(0, 512, 16)]; [d.rectangle([x, 0, x + 9, 512], fill=(74, 77, 84)) for x in range(0, 512, 128)]; T['soffD'] = (im, (4.4, 4.4), 0)      # 철골 보행교 밑: 골판 + 각관
    im = base(512, 512, '#cfcdc2', 3, 5); d = ImageDraw.Draw(im); [(d.rectangle([x, 0, x + 6, 512], fill=(160, 158, 148)), d.rectangle([x + 7, 0, x + 9, 512], fill=(228, 226, 216))) for x in range(0, 512, 20)]; T['corr'] = (im, (4, 4), 0)
    im = base(512, 512, '#8f9297', 2, 10); im = joints(im, 0, 128, .45, 3); T['soffS'] = (im, (4.8, 4.8), 0)      # 2층 옆복도 밑: 은색 판
    im = Image.new('RGB', (256, 256), (26, 27, 28)); d = ImageDraw.Draw(im); [(d.rectangle([0, y, 256, y + 9], fill=(96, 97, 97)), d.rectangle([0, y + 10, 256, y + 15], fill=(58, 59, 60))) for y in range(0, 256, 32)]; T['louv'] = (im, (3.2, 3.2), 0)
    im = Image.new('RGB', (256, 256), (34, 34, 34)); d = ImageDraw.Draw(im); [(d.rectangle([0, y, 256, y + 7], fill=(120, 112, 92)), d.rectangle([0, y + 8, 256, y + 11], fill=(70, 66, 58))) for y in range(0, 256, 21)]; T['louvG'] = (im, (2, 2.9), 0); T['gold'] = (base(512, 512, '#8f7047', 3, 7, 36), (8, 8), 0)
    T['paveG'] = (brick(1024, 1024, '#9b9892', '#7b7873', 20, 40, .1), (4.8, 4.8), 0); T['deckp'] = (brick(1024, 1024, '#a8a59c', '#8b887f', 16, 32, .06), (6, 6), 0); T['plz'] = (joints(base(1024, 1024, '#c8c1b4', 4, 4), 128, 64, .86, 2), (8, 8), 0); T['greenT'] = (joints(base(512, 512, '#a9bcae', 3, 7), 42.66, 42.66, .68, 2), (3.6, 3.6), 0)
    im = base(512, 512, '#85695b', 4, 5); d = ImageDraw.Draw(im); [(d.rectangle([0, y, 512, y + 3], fill=(70, 48, 40)), d.line([(0, y + 4), (512, y + 4)], fill=(164, 124, 108))) for y in range(0, 512, 32)]; T['wood'] = (im, (2.4, 2.4), 0)
    T['rfG'] = (base(512, 512, '#5b9477', 4, 9), (12, 12), 0); T['rfW'] = (joints(base(512, 512, '#dddfdc', 3, 7), 128, 128, .9), (12, 12), 0); T['rfC'] = (base(512, 512, '#a09b90', 5, 12), (12, 12), 0); T['dirt'] = (base(512, 512, '#c0a684', 6, 12), (14, 14), 0); T['belge'] = (joints(base(512, 512, '#c2b190', 4, 6), 128, 128, .82, 2), (2.4, 2.4), 0)
    im = A(256, 128); d = ImageDraw.Draw(im); [d.rectangle([x, 0, x + 5, 128], fill=(222, 224, 222, 255)) for x in range(4, 256, 18)]; T['barW'] = (im, (1.8, 1), 1)
    im = A(256, 128); d = ImageDraw.Draw(im); [d.rectangle([x, 0, x + 5, 128], fill=(66, 69, 76, 255)) for x in range(4, 256, 18)]; T['barD'] = (im, (1.8, 1), 1)
    im = A(256, 256); d = ImageDraw.Draw(im); d.rectangle([0, 0, 256, 256], fill=(74, 77, 82, 255)); [d.ellipse([x + (y // 16 % 2) * 8 + 2, y + 2, x + (y // 16 % 2) * 8 + 12, y + 12], fill=(0, 0, 0, 0)) for x in range(-16, 256, 16) for y in range(0, 256, 16)]; T['perf'] = (im, (.9, .9), 1)
    im = A(256, 256); d = ImageDraw.Draw(im); [d.rectangle([x, 0, x + 7, 256], fill=(206, 210, 212, 255)) for x in range(0, 256, 32)]; [d.rectangle([0, y, 256, y + 7], fill=(206, 210, 212, 255)) for y in (0, 84, 168, 249)]; T['cage'] = (im, (1.3, 1.2), 1)      # 방범창
    im = Image.new('RGBA', (256, 256), (150, 196, 200, 105)); d = ImageDraw.Draw(im); [d.line([(x, 256), (x + 90, 0)], fill=(226, 240, 242, 120), width=9) for x in (10, 120)]; T['glass'] = (im, (3, 3), 2)
    im = Image.new('RGB', (256, 176), (224, 223, 214)); d = ImageDraw.Draw(im); d.rectangle([0, 0, 255, 175], outline=(150, 149, 142), width=4); d.ellipse([22, 18, 162, 158], fill=(70, 72, 72), outline=(168, 168, 162), width=5); [d.ellipse([92 - q, 88 - q, 92 + q, 88 + q], outline=(176, 177, 172), width=2) for q in range(10, 68, 9)]; [d.line([(92, 88), (92 + 66 * np.cos(a), 88 + 66 * np.sin(a))], fill=(130, 132, 130), width=2) for a in np.arange(0, 6.28, .52)]; d.rectangle([184, 30, 240, 52], fill=(196, 196, 188)); [d.line([(184, y), (240, y)], fill=(170, 169, 162)) for y in range(80, 160, 9)]; T['ac'] = (im, (1, 1), 0)
    im = base(512, 512, '#d8c9a8', 2, 3); d = ImageDraw.Draw(im); k = 512 // 12      # 대림 가운데: 지그재그 모자이크
    cs = ['#2a2a2c', '#efece2', '#b06a45']
    for j in range(24):
        for i in range(12): q = (i + abs((j % 12) - 6)) // 2 % 3; d.rectangle([i * 512 / 12 + 1, j * 512 / 24 + 1, (i + 1) * 512 / 12 - 1, (j + 1) * 512 / 24 - 1], fill=H2(cs[q]))
    T['mosa'] = (im, (2.4, 7.2), 0)
    im = base(512, 384, '#e29a3c', 1.5, 2); d = ImageDraw.Draw(im); [d.rectangle([x, 0, x + 4, 384], fill=(236, 232, 222)) for x in (0, 256)]; T['orange'] = (joints(im, 128, 64, .9, 1, False), (7.2, 5.4), 0)
    im = base(512, 384, '#dddfe0', 1.5, 2); d = ImageDraw.Draw(im); [d.rectangle([x, y, x + 120, y + 26], fill=(150, 152, 156)) for y in range(0, 384, 64) for x in range((y // 64 % 3) * 60, 512, 260)]; T['strip'] = (joints(im, 0, 32, .88, 1, False), (7.2, 5.4), 0)
    for k, c in (('h0', '#8d5140'), ('h3', '#6f4038')): T[k] = (brick(1024, 512, c, '#a89a8c', 40, 40), (8, 4), 0)
    for k, c in (('h1', '#d6cfc0'), ('h2', '#b2aca0'), ('h4', '#e3e0d8')): T[k] = (base(1024, 512, c, 4, 7, 50), (10, 5), 0)
    im = joints(base(512, 384, '#c9cccc', 1.5, 2, 8), 64, 400, .9); d = ImageDraw.Draw(im); [(d.rectangle([x + 12, j * 128 + 22, x + 94, j * 128 + 106], fill=(238, 240, 240)), pane(d, x + 16, j * 128 + 26, x + 51, j * 128 + 102), pane(d, x + 55, j * 128 + 26, x + 90, j * 128 + 102)) for j in range(3) for x in (0, 128, 256, 384)]; T['twr'] = (im, (12, 9), 0)
    return T
if __name__ == '__main__':
    T = tex(); T['win'][0].save('/home/claude/sw/win.png'); T['shop'][0].save('/home/claude/sw/shop.png'); W = Image.new('RGB', (1900, 1500), (90, 90, 90)); x = y = h = 0
    for k, (im, _, a) in T.items():
        if k in ('win', 'shop'): continue
        q = im.copy(); q.thumbnail((232, 232))
        if x + q.width > 1900: x = 0; y += h + 4; h = 0
        W.paste(q.convert('RGB'), (x, y), q if a else None); ImageDraw.Draw(W).text((x + 3, y + 3), k, fill=(255, 0, 0)); x += q.width + 4; h = max(h, q.height)
    W.save('/home/claude/sw/tex.png'); a = T['win'][0].resize((800, 1000)); b = T['shop'][0].resize((1000, 1000)); Q = Image.new('RGB', (2000, 1000 + 790)); Q.paste(a, (0, 0)); Q.paste(b, (1000, 0)); Q.paste(W.resize((1000, 789)), (0, 1000)); Q.save('/home/claude/sw/all.jpg', quality=85)

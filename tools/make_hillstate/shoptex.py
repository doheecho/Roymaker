# 상가 유리벽 무늬(2026년 6월 거리뷰): 1층 가게·2층 창·둥근 모퉁이 커튼 유리·접이식 창. 글자는 일반 글꼴
import random
from PIL import Image, ImageDraw, ImageFilter
from skin import hx, mul, mix, granite, soft
K = 60
FT = ['']
def F(z):
    from PIL import ImageFont; return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc', z, index=1)
def txt(d, s, cx, cy, z, c): d.text((cx * K, cy * K), s, font=F(int(z * K)), fill=c, anchor='mm')
def room(w, h, q, top='#4a5350', bot='#2a3030', warm=.0):  # 유리 너머 가게 안: 천장등·선반·계산대·바닥
    W, H = int(w * K), int(h * K); im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im)
    for y in range(H): d.line((0, y, W, y), fill=mix(mix(top, bot, y / H), '#a8793e', warm * (1 - y / H)))
    for _ in range(int(w * 1.3)): x, y = q.uniform(0, W), q.uniform(.06, .24) * H; l = q.uniform(.3, .9) * K; d.polygon([(x, y), (x + l, y + 2), (x + l, y + 6), (x, y + 4)], fill=hx(q.choice(['#dfe6df', '#f1e4bd', '#c9d6d2'])))
    for _ in range(int(w * 2.4)):
        x = q.uniform(-.2, w) * K; b = q.uniform(.25, .9) * K; y = q.uniform(.38, .68) * H; c = q.choice(['#6d7470', '#8a8272', '#5b4a3a', '#a39c8c', '#3b4446', '#75665a']); d.rectangle((x, y, x + b, H * .93), fill=mul(c, .72))
        for j in range(3): d.line((x + 3, y + 8 + j * 15, x + b - 3, y + 8 + j * 15), fill=mul(c, 1.15), width=3)
    im = im.filter(ImageFilter.GaussianBlur(2.2)); d = ImageDraw.Draw(im)
    return im, d
def glaze(im, d, xs, c, w, h, sill=.18, head=.55, t=.055, door=None, dc=None):      # 창틀: 세로 xs, 위 고창 head
    R = lambda a, b, e, f, k: d.rectangle((a * K, b * K, e * K, f * K), fill=hx(k)); R(0, 0, w, .07, c); R(0, h - sill, w, h, c); R(0, head, w, head + t, c); [R(x - t / 2, 0, x + t / 2, h, c) for x in xs]; R(0, 0, t, h, c); R(w - t, 0, w, h, c)
    [d.line((x * K + 2, 0, x * K + 2, h * K), fill=mul(c, 1.5)) for x in xs]
    if door: a, b = door; k = dc or c; [R(x, head, x + .09, h, k) for x in (a, (a + b) / 2 - .045, b - .09)]; R(a, h - .24, b, h - .02, k); R(a, head, b, head + .1, k); R((a + b) / 2 - .14, h * .52, (a + b) / 2 - .1, h * .72, '#d5d8d8'); R((a + b) / 2 + .1, h * .52, (a + b) / 2 + .14, h * .72, '#d5d8d8')
def refl(im, s, a=.16):                                   # 길 건너 하늘·나무 반사
    q = random.Random(s); r = Image.new('RGB', im.size, hx('#a9bcc2')); d = ImageDraw.Draw(r); W, H = im.size
    for _ in range(26): x, y = q.uniform(0, W), q.uniform(.35, 1) * H; z = q.uniform(20, 60); d.ellipse((x - z, y - z * .6, x + z, y + z * .6), fill=hx(q.choice(['#3e5a3a', '#4f6b45', '#2f4630'])))
    return Image.blend(im, r.filter(ImageFilter.GaussianBlur(7)), a)
def tex():
    T = {}
    def front(nm, w=6.0, h=3.6, c='#26302f', warm=0., xs=(1.5, 3.0, 4.5), door=(2.9, 4.5), dc=None, fn=None, seed=1):
        q = random.Random(nm); im, d = room(w, h, q, warm=warm); im = refl(im, nm); d = ImageDraw.Draw(im); fn and fn(im, d, w, h, q); glaze(im, d, xs, c, w, h, door=door, dc=dc); T[nm] = im, [w, h]
    R = lambda d, a, b, e, f, k: d.rectangle((a * K, b * K, e * K, f * K), fill=hx(k))
    def yel(im, d, w, h, q):
        for x, s, bg, fg in ((.15, '부동산', '#f3c92c', '#1f2c6a'), (4.65, '부동산', '#f3c92c', '#c12d24')): R(d, x, .7, x + .62, 3.3, bg); [txt(d, k, x + .31, 1.15 + i * .78, .52, fg) for i, k in enumerate(s)]
        R(d, 1.6, .75, 2.9, 1.35, '#b0203c'); txt(d, '매매 · 전세', 2.25, 1.05, .25, '#ffffff'); [R(d, 1.62 + (i % 3) * .43, 1.5 + (i // 3) * .55, 1.98 + (i % 3) * .43, 1.96 + (i // 3) * .55, q.choice(['#f7f5ea', '#ffe27a', '#e9f0f7'])) for i in range(9)]; R(d, 5.35, .75, 5.9, 3.2, '#2a6fc0'); txt(d, '상담', 5.62, 1.3, .24, '#ffffff')
    front('g_yel', fn=yel, c='#8f9698', warm=.1)
    front('g_dark', c='#1e2b27', xs=(1.5, 2.9, 4.5), door=(2.9, 4.5))
    def bake(im, d, w, h, q): R(d, .1, .7, 1.2, 3.3, '#7fb0a6'); R(d, .25, 1.0, .7, 1.9, '#e9efe6'); [R(d, 4.75, 1.3 + j * .42, 5.9, 1.36 + j * .42, '#c49a5a') for j in range(4)]; [R(d, 4.8 + i * .22, 1.12 + j * .42, 4.95 + i * .22, 1.3 + j * .42, q.choice(['#c98a3e', '#a8672c', '#e0b060'])) for i in range(5) for j in range(4)]
    front('g_bake', c='#1f3a33', warm=.35, fn=bake, door=(2.2, 4.4), dc='#7a4526', xs=(1.25, 2.2, 4.4))
    def purp(im, d, w, h, q): [R(d, x, .62, x + .1, 3.4, q.choice(['#8d7aa8', '#9c8ab4', '#7c6a98'])) for x in (i * .11 for i in range(0, 13))]; R(d, 4.7, .8, 5.8, 2.2, '#4a2f86'); txt(d, '할인', 5.25, 1.3, .36, '#f6e04a'); txt(d, 'SALE', 5.25, 1.8, .24, '#ffffff'); [R(d, 1.7 + i * .3, 2.7, 1.9 + i * .3, 3.3, '#5a2f8a') for i in range(4)]
    front('g_purp', c='#3a3f44', fn=purp)
    def curt(im, d, w, h, q): [R(d, x * .12, .62, x * .12 + .07, 3.45, q.choice(['#d9dcd8', '#e6e8e3', '#c6cbc8'])) for x in range(int(w / .12))]
    front('g_curt', c='#b9bdc0', fn=curt, door=None)
    # 접이식 검은 창(모퉁이 가게)
    w, h = 7.6, 4.0; q = random.Random(4); im, d = room(w, h, q, '#3a3f40', '#1b1f20'); im = refl(im, 2, .22); d = ImageDraw.Draw(im); R(d, 0, 0, w, .55, '#121416'); [R(d, x, .55, x + .09, h, '#121416') for x in [i * w / 9 - .045 for i in range(10)]]; [R(d, 0, y, w, y + .06, '#121416') for y in (1.1, 1.75, 2.45, 3.1)]; [R(d, i * w / 9 + .12 + k * .36, 1.9, i * w / 9 + .38 + k * .36, 2.38, '#e9ece9') for i in range(9) for k in range(2)]; [R(d, i * w / 9 + .12 + k * .36, 1.25, i * w / 9 + .38 + k * .36, 1.66, '#b9c4c2') for i in range(9) for k in range(2)]; R(d, 0, 3.55, w, h, '#14171a'); T['g_fold'] = im, [w, h]
    # 벽돌 + 검은 문
    w, h = 7.2, 4.0; im = Image.new('RGB', (int(w * K), int(h * K)), hx('#4a2f28')); d = ImageDraw.Draw(im); q = random.Random(6)
    for j in range(int(h / .09)): [R(d, i * .24 + (j % 2) * .12 - .12, j * .09, i * .24 + (j % 2) * .12 + .1, j * .09 + .075, q.choice(['#7a4536', '#6a3b30', '#85503f', '#5d3429'])) for i in range(int(w / .24) + 2)]
    R(d, 0, 0, w, .8, '#8a6a48'); R(d, 0, .8, 1.3, h, '#2e4a42'); R(d, 2.3, 1.5, 3.0, 2.7, '#1d2224'); R(d, 4.2, .9, 6.9, h, '#17191b'); [R(d, x, 1.05, x + .5, 2.6, '#3c4648') for x in (4.4, 5.0, 5.7, 6.3)]; R(d, 5.0, 2.8, 6.2, 3.7, '#2b3032'); R(d, .2, 1.3, .6, 3.4, '#e9e6f2'); T['g_brick'] = im, [w, h]
    # 2층 창
    def up(nm, w=6.0, h=3.0, c='#a9afb3', xs=(1.3, 2.6, 3.9, 5.0), fn=None):
        q = random.Random(nm); im, d = room(w, h, q, '#59676a', '#333d40'); im = refl(im, nm, .3); d = ImageDraw.Draw(im); fn and fn(im, d, w, h, q); R(d, 0, 0, w, .08, c); R(d, 0, 2.86, w, h, c); R(d, 0, .78, w, .83, c); [R(d, x - .035, 0, x + .035, h, c) for x in (0.03, *xs, w - .03)]; T[nm] = im, [w, h]
    up('u_A', fn=lambda im, d, w, h, q: (R(d, .08, .08, 1.25, 2.86, '#e6e8ea'), [d.line(((.3 + i * .2) * K, 1.2 * K, (.5 + i * .2) * K, 1.9 * K), fill=hx('#a8adb2'), width=3) for i in range(2)]))
    up('u_O', fn=lambda im, d, w, h, q: (R(d, .1, 1.95, 5.9, 2.85, '#d9552b'), txt(d, '월요일 점심 진료', 3.0, 2.4, .5, '#ffffff')))
    up('u_B', fn=lambda im, d, w, h, q: [R(d, 2.65, .12 + j * .11, 5.0, .18 + j * .11, '#d3d8d8') for j in range(16)])
    up('u_P', fn=lambda im, d, w, h, q: (R(d, .15, .9, 2.5, 2.8, '#4a4a7c'), txt(d, '피부관리', 1.3, 1.5, .42, '#ffffff'), txt(d, '상담 환영', 1.3, 2.2, .26, '#e6d9f2'), R(d, 2.75, .9, 5.0, 2.8, '#2f6b52'), txt(d, '에스테틱', 3.87, 1.6, .42, '#f1f4ec')))
    def cur(nm, cs, fr, ban=False):
        w, h = 7.6, 3.2; q = random.Random(nm); im = Image.new('RGB', (int(w * K), int(h * K)), hx(cs[0])); d = ImageDraw.Draw(im); x = 0
        while x < w: b = q.uniform(.06, .16); R(d, x, 0, x + b, h, q.choice(cs)); x += b
        im = refl(im.filter(ImageFilter.GaussianBlur(1.3)), nm, .14); d = ImageDraw.Draw(im); R(d, 0, 0, w, .08, fr); R(d, 0, h - .1, w, h, fr); R(d, 0, .8, w, .86, fr); [R(d, i * w / 5 - .04, 0, i * w / 5 + .04, h, fr) for i in range(6)]; T[nm] = im, [w, h]
    cur('teal', ['#4f8f86', '#5fa196', '#77b3a8', '#478379', '#8cc2b6'], '#dfe5e3'); cur('teal2', ['#a5c9c9', '#b9d6d4', '#94bcbd', '#c9e0dd'], '#e9eeed')
    # 단지 바닥: 황토색 벽돌 포장(큰길)·회분홍 산책로 포장·주황 화강판 마당·화단 흙·자갈
    def brick(nm, pal, n, m, w, h, j_, dark=None, seed=40):
        q = random.Random(seed); im = Image.new('RGB', (512, 512), hx(j_)); d = ImageDraw.Draw(im); bw, bh = 512 / n, 512 / m
        for j in range(m):
            for i in range(-1, n + 1): x = (i + (j % 2) * .5) * bw; c = q.choice(pal if not (dark and q.random() < .07) else dark); d.rectangle((x + 1, j * bh + 1, x + bw - 2, (j + 1) * bh - 2), fill=mul(c, q.uniform(.94, 1.05)))
        T[nm] = im, [w, h]
    brick('pavt', ['#b5a590', '#bdae9a', '#ad9c86', '#c4b6a3', '#a8988a'], 16, 32, 3.2, 3.2, '#8d8071', ['#8a7d72', '#92857c'], 41); brick('pavw', ['#b3a6a0', '#bcb0a9', '#a99b95', '#c1b7b0'], 16, 32, 3.2, 3.2, '#8b807a', ['#8f6f63', '#96786b'], 42); brick('sandp', ['#cfa987', '#d6b394', '#c79f7c', '#dabb9f'], 8, 16, 4.8, 4.8, '#a98a6e', None, 43)
    for nm, base, dots, r, s, sd in (('mulch', '#5d4b3c', ['#4a3b2f', '#6e5a48', '#7c6650', '#3f3228', '#65704a', '#7a4a3a'], 7, 4, 44), ('gravel', '#a5a39e', ['#8f8d88', '#b8b6b1', '#c7c5c0', '#7f7d79', '#9b958c'], 5, 2.4, 45)):
        q = random.Random(sd); im = Image.new('RGB', (512, 512), hx(base)); d = ImageDraw.Draw(im)
        for _ in range(5200): x, y = q.uniform(-4, 512), q.uniform(-4, 512); a = q.uniform(2, r); b = a if nm == 'gravel' else q.uniform(1.5, 3); d.ellipse((x, y, x + a, y + b), fill=hx(q.choice(dots)))
        T[nm] = im, [s, s]
    # 안내판·표지·분리수거함 그림
    w, h = 1.05, 2.4; im = Image.new('RGB', (210, 480), hx('#4a5066')); d = ImageDraw.Draw(im); d.rectangle((18, 90, 192, 300), fill=hx('#e9ecef')); q = random.Random(46); [d.polygon([(x, y), (x + 26, y - 8), (x + 34, y + 10), (x + 8, y + 20)], fill=hx(q.choice(['#8fb07a', '#c9b27a', '#7f9fb8', '#b88f8f']))) for x in range(30, 160, 40) for y in range(120, 280, 40)]; d.text((105, 55), '단지안내도', font=F(28), fill='#ffffff', anchor='mm'); [d.line((24, y, 24 + q.randint(70, 150), y), fill=hx('#aeb4c6'), width=4) for y in range(325, 420, 18)]; T['bmap'] = im, [w, h]
    im = Image.new('RGB', (210, 480), hx('#4a5066')); d = ImageDraw.Draw(im); d.text((105, 55), '종합안내', font=F(28), fill='#ffffff', anchor='mm')
    for i in range(7): y = 100 + i * 44; d.rectangle((18, y, 192, y + 34), fill=hx('#5f6680')); d.text((40, y + 17), str(101 + i * 2), font=F(20), fill='#f0d9a0', anchor='lm'); d.polygon([(165, y + 10), (182, y + 17), (165, y + 24)], fill=hx('#e9ecef'))
    T['bdir'] = im, [w, h]
    im = Image.new('RGB', (256, 256), hx('#d23a34')); d = ImageDraw.Draw(im); d.ellipse((8, 8, 248, 248), fill=hx('#f4f4f2'), outline=hx('#c62f2a'), width=26); d.text((128, 104), '차량', font=F(54), fill='#23262a', anchor='mm'); d.text((128, 164), '진입금지', font=F(44), fill='#23262a', anchor='mm'); T['stopc'] = im, [1, 1]
    im = Image.new('RGB', (512, 128), hx('#f0c62c')); d = ImageDraw.Draw(im); d.text((256, 64), '차량 출입금지', font=F(66), fill='#1b1d20', anchor='mm'); T['ybar'] = im, [2, .5]
    im = Image.new('RGB', (640, 200), hx('#dfe1e0')); d = ImageDraw.Draw(im); [(d.rectangle((x * 128 + 6, 30, x * 128 + 122, 196), fill=hx(c)), d.rectangle((x * 128 + 30, 52, x * 128 + 98, 78), fill=hx('#22262a')), d.text((x * 128 + 64, 128), s, font=F(28), fill='#ffffff', anchor='mm')) for x, (c, s) in enumerate((('#3f7fb8', '종이'), ('#4f9a5a', '유리'), ('#d08a2f', '캔'), ('#8a5aa8', '비닐'), ('#c84a3f', '플라'))) ]; T['bins'] = im, [5, 1.5]
    # 아파트 공동 현관 자동문·필로티 안쪽 유리, 평난간(투명)
    w, h = 3.8, 2.8; q = random.Random(31); im, d = room(w, h, q, '#8a8f8c', '#5c6062', .12); im = refl(im, 31, .2); d = ImageDraw.Draw(im); fr = '#2b2f34'; [R(d, x, 0, x + .07, h, fr) for x in (0, .78, 1.865, 2.95, 3.73)]; R(d, 0, 0, w, .1, fr); R(d, 0, .55, w, .68, fr); R(d, 0, h - .14, w, h, fr); R(d, .2, 1.25, .6, 2.0, '#1a1d20'); R(d, .26, 1.32, .54, 1.55, '#5f86a0'); [R(d, x, 1.45, x + .04, 2.0, '#cfd4d6') for x in (1.78, 1.97)]; R(d, 1.2, 1.1, 2.6, 1.14, '#dfe6e6'); R(d, 1.3, .2, 2.5, .46, '#3a3f45'); T['door'] = im, [w, h]
    w, h = 3.4, 3.2; q = random.Random(32); im, d = room(w, h, q, '#6b7274', '#3c4144', .05); im = refl(im, 32, .14); d = ImageDraw.Draw(im); [R(d, x, 0, x + .07, h, '#33383d') for x in (0, 1.1, 2.2, 3.33)]; R(d, 0, 0, w, .1, '#33383d'); R(d, 0, 2.3, w, 2.36, '#33383d'); R(d, 0, h - .3, w, h, '#77797e'); T['lobby'] = im, [w, h]
    # 시계탑 격자창
    w, h = 2.4, 6.4; q = random.Random(12); im = Image.new('RGB', (int(w * K), int(h * K)), hx('#3a4442')); d = ImageDraw.Draw(im); [R(d, i * .8 + .05, j * .8 + .05, i * .8 + .75, j * .8 + .75, q.choice(['#56635f', '#66746f', '#4a5653', '#74827c', '#5d6b68'])) for i in range(3) for j in range(8)]; [R(d, 0, j * .8 + .36, w, j * .8 + .44, '#9aa39f') for j in range(8)]; T['lat'] = im, [w, h]
    # 갈색 갤러리문·보도 붉은 도색
    im = Image.new('RGB', (240, 240), hx('#4a3d38')); d = ImageDraw.Draw(im); [d.rectangle((0, y, 240, y + 5), fill=hx('#6a5951')) for y in range(0, 240, 12)]; [d.rectangle((x, 0, x + 5, 240), fill=hx('#3a302c')) for x in (0, 118, 235)]; T['gal'] = im, [2, 2]
    # 둘레 건물: 세로 골 돌판, 파란 유리벽, 갈색 벽돌, 주황 돌판, 옅은 돌판
    im = Image.new('RGB', (768, 512), hx('#777678')); d = ImageDraw.Draw(im); q = random.Random(21); x = 0
    while x < 768:
        b = q.choice([40, 52, 64, 78]); c = q.choice(['#7b7a7c', '#727173', '#838284', '#6c6b6e']); d.rectangle((x, 0, x + b, 512), fill=hx(c)); [d.line((x, y, x + b, y), fill=mul(c, .84), width=2) for y in range(q.randrange(60), 512, 86)]; x += b
        e = q.choice([7, 7, 12, 30]); d.rectangle((x, 0, x + e, 512), fill=hx('#2c2c2f')); d.line((x + e, 0, x + e, 512), fill=hx('#918f92'), width=2); x += e
    T['rstrip'] = im, [12, 8]
    im = Image.new('RGB', (512, 512), hx('#666468')); d = ImageDraw.Draw(im); q = random.Random(51); [(d.rectangle((x, y, x + 63, y + 127), fill=hx(q.choice(['#5e6068', '#666870', '#565860', '#6b6d75']))), d.line((x, y + 127, x + 63, y + 127), fill=hx('#47464a'), width=3)) for x in range(0, 512, 64) for y in range(0, 512, 128)]; T['dstone'] = im, [4, 4]
    def cw(nm, n, m, pal, fr, w, h, t=5, K_=64):
        q = random.Random(nm); im = Image.new('RGB', (n * K_, m * K_), hx(fr)); d = ImageDraw.Draw(im)
        for i in range(n):
            for j in range(m):
                c = hx(q.choice(pal)); [d.rectangle((i * K_ + t, j * K_ + t + k * 9, (i + 1) * K_ - t, j * K_ + t + k * 9 + 9), fill=mul(c, 1.12 - .04 * k)) for k in range(6)]
        T[nm] = im, [w, h]
    cw('cwblue', 8, 4, ['#3a6f9c', '#4480ad', '#2f5f8a', '#5591ba', '#386a94'], '#1f3448', 9.6, 6.4); cw('cwteal', 8, 4, ['#7fb5b8', '#8fc3c4', '#6fa5aa', '#a3d0cf', '#5f979e'], '#dfe6e6', 12, 6, 3); cw('cwblk', 6, 4, ['#3d444a', '#485056', '#343a40', '#59636a'], '#24282b', 9, 6, 4); cw('band', 10, 1, ['#6f7c88', '#7c8994', '#65727e', '#8996a0'], '#3c444c', 15, 1.5, 4)
    T['stone'] = granite(9.6, random.Random(22), ['#cfd1d3', '#c8cacd', '#d6d8da', '#c3c6c9'], 1.2, .8, 6.4)[0], [9.6, 6.4]; T['clay'] = granite(8, random.Random(23), ['#c69268', '#cc9a70', '#bd8a60', '#c8966c'], 1.0, 1.0, 8)[0], [8, 8]
    im = Image.new('RGB', (480, 480), hx('#9a8a7c')); d = ImageDraw.Draw(im); q = random.Random(24); [d.rectangle((i * 30 + (j % 2) * 15 - 15, j * 10, i * 30 + (j % 2) * 15 + 12, j * 10 + 7), fill=hx(q.choice(['#86705f', '#7a6555', '#937c6a', '#6c594c', '#a08a77']))) for j in range(48) for i in range(17)]; T['bri'] = im, [3.6, 3.6]
    im = Image.new('RGB', (480, 480), hx('#8f7b70')); d = ImageDraw.Draw(im); [d.rectangle((i * 30 + (j % 2) * 15 - 15, j * 10, i * 30 + (j % 2) * 15 + 12, j * 10 + 7), fill=hx(q.choice(['#a5867a', '#997a6d', '#b19285', '#8d6f63']))) for j in range(48) for i in range(17)]; T['brir'] = im, [3.6, 3.6]
    im = Image.new('RGB', (256, 256), hx('#5b6066')); d = ImageDraw.Draw(im); [(d.rectangle((x, 0, x + 3, 256), fill=hx('#3a3e43')), d.line((x + 5, 0, x + 5, 256), fill=hx('#7a8087'), width=2)) for x in range(0, 256, 32)]; T['zinc'] = im, [3.2, 3.2]
    im = Image.new('RGB', (512, 256), hx('#e4e5e4')); d = ImageDraw.Draw(im); [d.line((x, 0, x, 256), fill=hx('#cfd1d1'), width=2) for x in range(0, 512, 32)]; [d.line((0, y, 512, y), fill=hx('#d6d8d8'), width=1) for y in (128,)]; T['hall'] = im, [8, 4]
    return T
if __name__ == '__main__':
    T = tex(); P = Image.new('RGB', (1700, 1250), (70, 70, 70)); x = y = 0
    for k, (im, s) in T.items():
        if x + im.width > 1700: x, y = 0, y + 245
        P.paste(im, (x, y)); ImageDraw.Draw(P).text((x + 3, y + 3), k, fill='red'); x += im.width + 4
    P.save('/home/claude/w/tex.jpg', quality=88)

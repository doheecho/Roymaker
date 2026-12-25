# 무늬 그림: 이름 → (PNG/WebP 바이트, [가로 m, 세로 m])
import io, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
from scipy.ndimage import gaussian_filter
R = random.Random(7); F = '/usr/share/fonts/opentype/noto/NotoSansCJK-%s.ttc'
font = lambda s, w='Bold': ImageFont.truetype(F % w, s, index=1)
def hx(c): c = c.lstrip('#'); return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
def noise(im, a, seed=1, blur=0):
    n = np.random.default_rng(seed).normal(0, a, im.size[::-1]).astype(np.float32)
    if blur: n = gaussian_filter(n, blur, mode='wrap') * blur * 2
    return Image.fromarray(np.clip(np.asarray(im, np.float32) + n[..., None], 0, 255).astype(np.uint8))
W, H = 256, 1024; FH = H // 4                          # 한 그림 = 4개 층
GL = ['#5d9a9c', '#4f8b8f', '#6ba9a6', '#46777c', '#3e5b61', '#87b9b6', '#8a8f93', '#59707a', '#73a9b4']
def win(d, x0, y0, x1, y1, n=2, fr='#eceff0', open_=True, lw=4):
    d.rectangle((x0 - lw, y0 - lw, x1 + lw, y1 + lw), fill=hx(fr)); w = (x1 - x0) / n
    for i in range(n):
        a, b = x0 + i * w + lw / 2, x0 + (i + 1) * w - lw / 2; c = hx(R.choice(GL)); d.rectangle((a, y0, b, y1), fill=c)
        d.polygon([(a, y0), (a + (b - a) * .55, y0), (a, y0 + (y1 - y0) * .6)], fill=tuple(min(255, v + 22) for v in c))
        if R.random() < .3: d.rectangle((a, y0, b, y0 + (y1 - y0) * R.uniform(.25, .9)), fill=hx(R.choice(['#cfd3d2', '#b9bfc2', '#dcd8cc', '#5b6468'])))
def column(wall, wins, seam=True, corr=0, w=W):        # wins(d, y) — 층마다 창
    im = Image.new('RGB', (w, H), hx(wall)); d = ImageDraw.Draw(im); c = hx(wall); dk = tuple(int(v * .86) for v in c); lt = tuple(min(255, int(v * 1.05)) for v in c)
    if corr:
        for x in range(0, w, corr): d.rectangle((x, 0, x + corr * .45, H), fill=dk); d.line((x + corr * .5, 0, x + corr * .5, H), fill=lt)
    for k in range(4):
        y = k * FH; wins(d, y)
        if seam: d.rectangle((0, y, w, y + 3), fill=tuple(int(v * .72) for v in c))
    return noise(im, 2.2, 3)
def tiles():
    T = {}
    T['n_navy'] = column('#46536f', lambda d, y: win(d, 22, y + 66, 234, y + 158, 2)), [4.2, 10.6]
    T['n_dark'] = column('#74737d', lambda d, y: (win(d, 24, y + 66, 122 + R.choice([0, 60]), y + 158, 2)), corr=0), [4.2, 10.6]
    T['n_lite'] = column('#c8cad4', lambda d, y: (win(d, 92, y + 74, 158, y + 134, 2), d.ellipse((206, y + 70, 216, y + 80), fill=(120, 122, 130))), corr=9), [4, 10.6]
    T['n_gray'] = column('#8d8d97', lambda d, y: (win(d, 14, y + 60, 118, y + 168, 2), win(d, 142, y + 60, 240, y + 168, 2))), [3.2, 10.6]
    T['n_stair'] = column('#a9abb4', lambda d, y: win(d, 70, y + 84, 186, y + 176, 2, '#dfe2e4')), [2.8, 10.6]
    T['n_base'] = column('#6e6e78', lambda d, y: win(d, 50, y + 70, 206, y + 160, 2, '#d8dadc'), corr=10), [4, 10.6]
    def balc(d, y): d.rectangle((0, y, W, y + FH), fill=hx('#3b474b')); win(d, 6, y + 34, W - 6, y + FH - 30, 4, '#e6e9ea', lw=5); d.rectangle((0, y, W, y + 26), fill=hx('#4a5053'))
    T['s_balc'] = column('#e9eaee', balc, False), [4, 10.6]
    T['s_wall'] = column('#eeeff2', lambda d, y: win(d, 30, y + 72, 226, y + 168, 2)), [2.4, 10.6]
    T['s_plain'] = column('#e8e9ed', lambda d, y: None), [2.4, 10.6]
    T['s_stair'] = column('#f3f3f5', lambda d, y: win(d, 66, y + 80, 190, y + 172, 2, '#c9ced2')), [3, 10.6]
    def small(d, y): d.rectangle((14, y + 30, 242, y + FH - 26), fill=hx('#40494c')); win(d, 20, y + 38, 160, y + FH - 34, 2, '#eef0f0', lw=5); win(d, 176, y + 38, 236, y + FH - 34, 1, '#eef0f0', lw=5)
    T['o_white'] = column('#e9e8e6', small), [4.6, 10.6]; T['o_beige'] = column('#cbbeb6', small), [4.6, 10.6]; T['o_gray'] = column('#8f8b89', small), [4.6, 10.6]
    def corr(wall): return lambda d, y: (d.rectangle((0, y, W, y + FH), fill=hx(wall)), win(d, 4, y + 78, W - 4, y + 160, 5, '#eef1f4'), d.line((0, y + 60, W, y + 60), fill=tuple(int(v * .85) for v in hx(wall)), width=2))
    T['c_blue'] = column('#7389b9', corr('#7389b9'), False), [6, 10.6]; T['c_sky'] = column('#b3c4e0', corr('#b3c4e0'), False), [6, 10.6]; T['c_white'] = column('#eceef3', corr('#eceef3'), False), [6, 10.6]
    T['corrL'] = column('#c3c6cf', lambda d, y: None, corr=16), [3.2, 10.6]; T['corrD'] = column('#74757e', lambda d, y: None, corr=16), [3.2, 10.6]; T['corrW'] = column('#e2e3e6', lambda d, y: None, corr=16), [3.2, 10.6]
    return T
def blocks(w, h, rows, cols, base, cs, gap=2, off=.5, jit=0):
    im = Image.new('RGB', (w, h), hx(base)); d = ImageDraw.Draw(im); bh, bw = h / rows, w / cols; q = random.Random(5)
    for j in range(rows):
        for i in range(-1, cols + 1):
            x = i * bw + (j % 2) * bw * off; c = hx(cs[((i % cols) * 7 + j * 5 + (i % cols) * j) % len(cs)]); d.rectangle((x + gap / 2, j * bh + gap / 2, x + bw - gap / 2, (j + 1) * bh - gap / 2), fill=c); d.line((x + gap / 2, j * bh + gap / 2, x + bw - gap / 2, j * bh + gap / 2), fill=tuple(min(255, v + 16) for v in c))
    return im
def rail(w=512, h=128, n=32, col=(95, 100, 105), flat=False):
    im = Image.new('RGBA', (w, h), (*col, 0)); d = ImageDraw.Draw(im); a = (*col, 255)
    for i in range(n): x = i * w / n; d.rectangle((x, 6, x + (3 if not flat else 4), h), fill=a)
    d.rectangle((0, 0, w, 9), fill=a); d.rectangle((0, h - 10, w, h - 4), fill=a); d.rectangle((0, 26, w, 30), fill=a); return im
def park():                                            # 주차 한 칸 2.4 × 5
    im = noise(Image.new('RGB', (128, 256), hx('#6b6b6d')), 7, 9); d = ImageDraw.Draw(im); d.rectangle((0, 0, 3, 256), fill=(232, 232, 228)); d.rectangle((124, 0, 128, 256), fill=(232, 232, 228)); d.rectangle((0, 0, 128, 5), fill=(232, 232, 228)); return im
def stripes(a, b, w=256, h=64, n=8, sk=30):
    im = Image.new('RGB', (w, h), hx(a)); d = ImageDraw.Draw(im); s = w / n
    for i in range(-2, n + 2, 2): d.polygon([(i * s, 0), ((i + 1) * s, 0), ((i + 1) * s + sk, h), (i * s + sk, h)], fill=hx(b))
    return im
def atlas():
    A = Image.new('RGBA', (2048, 2048), (0, 0, 0, 0)); d = ImageDraw.Draw(A); cell = {}
    def put(k, x, y, w, h, fn): im = Image.new('RGBA', (w, h), (242, 244, 247, 0) if k[0] in 'w' or k in ('byucksan', 'cheong', 'arrow', 'oneway', 'slow') else (51, 53, 59, 0) if k[0] == 'k' else (0, 0, 0, 0)); fn(ImageDraw.Draw(im), w, h, im); A.paste(im, (x, y)); cell[k] = (x / 2048, y / 2048, (x + w) / 2048, (y + h) / 2048)
    tx = lambda s, z, c, bg=None, wt='Bold': (lambda d, w, h, im: (bg and d.rectangle((0, 0, w, h), fill=hx(bg)), d.text((w / 2, h / 2), s, font=font(z, wt), fill=hx(c), anchor='mm')))
    for i, n in enumerate(['101', '102', '103', '105', '106', '107', '108', '109', '110']): put('k' + n, (i % 5) * 200, (i // 5) * 110, 190, 100, tx(n, 92, '#33353b')); put('w' + n, 1024 + (i % 5) * 200, (i // 5) * 110, 190, 100, tx(n, 88, '#f2f4f7'))
    def by(d, w, h, im):
        t = Image.new('RGBA', (1000, 150), (240, 243, 247, 0)); ImageDraw.Draw(t).text((500, 70), 'BYUCKSAN', font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc', 150), fill=(240, 243, 247), anchor='mm'); im.paste(t.rotate(-90, expand=True), (0, 0))
    put('byucksan', 0, 230, 150, 1000, by); put('cheong', 160, 230, 300, 150, tx('청계', 130, '#f2f4f7'))
    e = [('101', 3), ('102', 3), ('103', 3), ('105', 3), ('106', 4), ('107', 4), ('108', 3)]; n = 0
    for b, m in e:
        for i in range(m): put(f'e{b}_{i}', 480 + (n % 5) * 310, 230 + (n // 5) * 76, 300, 70, (lambda s: tx(s, 46, '#4a4d52', '#eef0f1'))(f'{i * 2 + 1}   {b}   {i * 2 + 2}')); n += 1
    put('e109a', 480 + 3 * 310, 230 + 4 * 76, 300, 70, tx('1   109   8', 46, '#4a4d52', '#c9cacd')); put('e109b', 480, 230 + 5 * 76, 300, 70, tx('9  109  16', 46, '#4a4d52', '#e6e8e9')); put('e110a', 790, 230 + 5 * 76, 300, 70, tx('1  110  9', 46, '#4a4d52', '#c9cacd')); put('e110b', 1100, 230 + 5 * 76, 300, 70, tx('10  110  18', 46, '#4a4d52', '#c9cacd'))
    for i in range(1, 6):
        def pk(d, w, h, im, i=i): d.rectangle((0, 0, w, 76), fill=hx('#4d86b4')); d.rectangle((0, 76, w, h), fill=hx('#eef0f1')); d.text((w / 2, 36), f'P{i}', font=font(62), fill=(255, 255, 255), anchor='mm'); d.text((w * .24, 116), 'OUT', font=font(52), fill=(50, 54, 60), anchor='mm'); d.text((w * .8, 116), 'IN', font=font(52), fill=(50, 54, 60), anchor='mm'); d.text((w / 2, 116), '제한높이 2.1m', font=font(22), fill=(200, 60, 50), anchor='mm')
        put(f'P{i}', 480 + ((i - 1) % 3) * 520, 700 + ((i - 1) // 3) * 170, 510, 156, pk)
    put('h23', 480, 1050, 700, 90, tx('제한높이 2.3M', 64, '#b23a3a', '#b9b4b0')); put('academy', 1200, 1050, 700, 90, tx('솔 어린이아카데미', 66, '#e8d27a', '#5a3a30')); put('emart', 0, 1250, 700, 120, lambda d, w, h, im: (d.rectangle((0, 0, w, h), fill=hx('#55585c')), d.text((w / 2, h / 2), 'emart24', font=font(92, 'Black'), fill=hx('#f6b62c'), anchor='mm')))
    put('office', 720, 1250, 560, 110, tx('관리사무소', 78, '#ffffff', '#2f4d7c')); put('senior', 1290, 1250, 560, 110, tx('청계벽산 경로당', 66, '#3b2c22', '#e9e3d6')); put('sangga', 0, 1390, 900, 110, tx('벽산상가   유료주차장', 72, '#ffffff', '#3b56a0')); put('gs', 910, 1390, 600, 110, tx('GS25', 90, '#ffffff', '#1c74c4', 'Black'))
    put('tkd', 1520, 1390, 420, 110, tx('어린이 보호', 66, '#a33a20', '#f3c33c'))
    def bd(d, w, h, im): d.rectangle((0, 0, w, h), fill=hx('#f3f4f4')); d.rectangle((0, h - 90, w, h), fill=hx('#2d4a83')); d.text((w / 2, 36), '청계벽산아파트', font=font(34), fill=hx('#2d4a83'), anchor='mm'); [d.rectangle((40 + (i % 3) * 85, 100 + (i // 3) * 62 - (i % 3) * 10, 110 + (i % 3) * 85, 130 + (i // 3) * 62 - (i % 3) * 10), fill=hx('#9fc08a' if i % 2 else '#e6c37a')) for i in range(9)]
    put('board', 0, 1520, 320, 400, bd)
    def disc(d, w, h, im): d.ellipse((2, 2, w - 2, h - 2), fill=(245, 245, 245), outline=(150, 155, 160), width=6); d.text((w / 2, h * .42), '블루밍', font=font(26), fill=(90, 90, 100), anchor='mm'); d.text((w / 2, h * .64), '청계벽산', font=font(24), fill=(200, 70, 90), anchor='mm')
    put('disc', 340, 1520, 140, 140, disc)
    def arr(d, w, h, im): d.rectangle((w * .42, h * .35, w * .58, h), fill=(240, 240, 236)); d.polygon([(w * .5, 0), (w * .1, h * .4), (w * .9, h * .4)], fill=(240, 240, 236))
    put('arrow', 340, 1680, 90, 240, arr); put('oneway', 500, 1520, 300, 150, tx('일방', 130, '#eeeeea')); put('slow', 500, 1680, 300, 150, tx('천천히', 94, '#eeeeea')); put('fire', 820, 1520, 700, 160, lambda d, w, h, im: (d.rectangle((4, 4, w - 4, h - 4), outline=hx('#e3b23c'), width=8), d.text((w / 2, h / 2), '소방차전용', font=font(110), fill=hx('#e3b23c'), anchor='mm')))
    def mural(d, w, h, im):
        d.rectangle((0, 0, w, h), fill=hx('#9ccbe6')); d.rectangle((0, h * .62, w, h), fill=hx('#7fb069')); q = random.Random(3)
        for i in range(9): x = q.uniform(0, w); d.ellipse((x - 60, h * .5, x + 60, h * .9), fill=hx(q.choice(['#5b9a57', '#86b85f', '#4d8f7a'])))
        for i in range(6): x = q.uniform(0, w); d.ellipse((x, 14, x + 70, 40), fill=(255, 255, 255))
    put('mural', 820, 1700, 1100, 200, mural); return A, cell
def textures():
    T = {k: (im, t) for k, (im, t) in tiles().items()}
    T['asphalt'] = noise(noise(Image.new('RGB', (256, 256), hx('#68686b')), 9, 1), 3, 2, 3), [7, 7]; T['park'] = park(), [2.45, 5]
    T['grass'] = noise(noise(Image.new('RGB', (256, 256), hx('#5c7a3a')), 13, 4), 4, 5, 3), [7, 7]; T['lawn'] = noise(Image.new('RGB', (128, 128), hx('#7ea850')), 11, 4), [5, 5]
    ck = Image.new('RGB', (256, 256)); d = ImageDraw.Draw(ck); [d.rectangle((i * 32, j * 32, i * 32 + 30, j * 32 + 30), fill=hx(('#8a8a8a', '#5f6062')[(i + j) % 2])) for i in range(8) for j in range(8)]; T['checker'] = noise(ck, 5, 6), [3.2, 3.2]
    T['paver'] = noise(blocks(256, 256, 8, 4, '#8f8d88', ['#b9b6b0', '#adaaa4', '#c2bfb8', '#a5a29c']), 4, 7), [3, 3]
    rb = Image.new('RGB', (256, 256)); d = ImageDraw.Draw(rb); [d.rectangle((i * 64, j * 64, i * 64 + 62, j * 64 + 62), fill=hx(('#8e3f38', '#39694f')[(i + j) % 2])) for i in range(4) for j in range(4)]; T['rubber'] = noise(rb, 7, 8), [4, 4]
    T['mat'] = noise(blocks(256, 256, 6, 6, '#4c4f53', ['#686b6f', '#606368', '#707377'], off=0), 5, 9), [4, 4]
    T['stone'] = noise(blocks(512, 512, 14, 9, '#7d7466', ['#b3a791', '#a89c87', '#bdb19b', '#9f947f', '#b0a38a'], 3, .43), 7, 10), [3.6, 3.0]
    T['conc'] = noise(noise(Image.new('RGB', (256, 256), hx('#bdb3aa')), 4, 11), 5, 12, 6), [6, 6]; T['curb'] = noise(Image.new('RGB', (64, 64), hx('#b5b3ad')), 5, 13), [2, 2]
    T['brick'] = noise(blocks(256, 256, 20, 7, '#8d7a70', ['#8a4a3c', '#7f4236', '#944f40', '#86473a', '#9a5747'], 2), 4, 14), [1.9, 1.7]
    hb = blocks(256, 256, 12, 6, '#7d675d', ['#7c4a3e', '#6f4238', '#885143'], 2); d = ImageDraw.Draw(hb); [d.rectangle((14 + i * 43 + (j % 2) * 21, 64 + j * 21, 34 + i * 43 + (j % 2) * 21, 80 + j * 21), fill=(38, 32, 30)) for j in range(7) for i in range(-1, 6)]; T['brickh'] = noise(hb, 4, 15), [2.2, 1.6]
    T['roofg'] = noise(noise(Image.new('RGB', (256, 256), hx('#3f7f63')), 5, 16), 7, 17, 7), [12, 12]; T['shingle'] = noise(blocks(256, 256, 14, 7, '#5a3b31', ['#7a5043', '#6f483c', '#83584a', '#664237'], 2), 5, 18), [3, 3]
    T['tile'] = noise(blocks(256, 256, 24, 14, '#a59b98', ['#d8cfc8', '#d2c8c2', '#ddd5ce'], 2, 0), 3, 19), [3.6, 3.4]
    pv = Image.new('RGB', (256, 128), hx('#c8ccd2')); d = ImageDraw.Draw(pv); [d.rectangle((i * 32 + 2, j * 32 + 2, i * 32 + 29, j * 32 + 29), fill=hx('#27365c')) for i in range(8) for j in range(4)]; T['solar'] = pv, [2, 1]
    T['ramp'] = noise(Image.fromarray(np.tile(np.where((np.arange(128) % 16 < 5)[:, None, None], np.array([70, 105, 92]), np.array([105, 158, 135])), (1, 128, 1)).astype(np.uint8)), 6, 20), [2, 2]
    T['warn'] = stripes('#e8c22f', '#24262a'), [2, .5]; T['hump'] = stripes('#ecece6', '#e2b437', 256, 128, 8, 50), [6, 2.6]; T['canopy'] = stripes('#3f8d78', '#cfcab4', 256, 64, 8, 0), [2.4, .6]
    q = Image.new('RGB', (128, 128), (150, 150, 150)); d = ImageDraw.Draw(q); [d.ellipse((x, y, x + R.uniform(4, 9), y + R.uniform(3, 7)), fill=(v, v, v)) for x, y, v in [(R.uniform(-5, 128), R.uniform(-5, 128), R.choice([255, 225, 150, 190, 125, 240])) for _ in range(1500)]]; T['leaf'] = q, [2.2, 2.2]
    T['rail'] = rail(), [4, 1]; T['fence'] = rail(col=(168, 170, 168), n=30), [4, 1.1]; T['wfence'] = rail(col=(236, 236, 232), n=26), [3.4, 1]
    gl = Image.new('RGB', (256, 256), hx('#36465f')); d = ImageDraw.Draw(gl)
    for i in range(4):
        for j in range(4): c = hx(R.choice(['#4f9aa3', '#5aa6ac', '#458b98', '#6bb2b0', '#3f7f96', '#7fbdb0', '#4a8fae'])); d.rectangle((i * 64 + 3, j * 64 + 3, i * 64 + 60, j * 64 + 60), fill=c); d.polygon([(i * 64 + 3, j * 64 + 3), (i * 64 + 40, j * 64 + 3), (i * 64 + 3, j * 64 + 44)], fill=tuple(min(255, v + 16) for v in c))
    T['glass'] = gl, [4.4, 4.4]
    fr = Image.new('RGB', (512, 384), hx('#2b2e31')); d = ImageDraw.Draw(fr)
    for i in range(4): d.rectangle((i * 128 + 6, 20, i * 128 + 122, 378), fill=hx('#3d4b50')); d.rectangle((i * 128 + 14, 30, i * 128 + 114, 372), fill=hx(R.choice(['#55686b', '#4a5a5f', '#62706c'])))
    for _ in range(110): x, y = R.uniform(14, 490), R.choice([205, 260, 315, 360]); d.rectangle((x, y - R.uniform(12, 34), x + R.uniform(8, 20), y), fill=hx(R.choice(['#7d5a52', '#8d7f58', '#9a9a92', '#5f7a86', '#64806a', '#857058', '#6f777b'])))
    d.rectangle((0, 372, 512, 384), fill=hx('#8a8580')); T['front'] = noise(fr, 3, 30), [6, 3.4]
    st = Image.new('RGB', (128, 128), hx('#b9bbbb')); d = ImageDraw.Draw(st); [(d.rectangle((0, y, 128, y + 2), fill=hx('#8f9293')), d.rectangle((0, y + 3, 128, y + 5), fill=hx('#d0d2d2'))) for y in range(0, 128, 12)]; T['shutter'] = st, [1.6, 1.6]
    T['tileb'] = noise(blocks(256, 256, 24, 14, '#a3977f', ['#d9c9a4', '#d2c19c', '#dfd0ad'], 2, 0), 3, 31), [3.6, 3.4]; T['tilep'] = noise(blocks(256, 256, 24, 14, '#97868a', ['#cfb6b4', '#c7adac', '#d6bfbc'], 2, 0), 3, 32), [3.6, 3.4]
    T['stonew'] = noise(blocks(256, 256, 22, 5, '#5c554d', ['#8a8177', '#7b7269', '#978d81', '#6f675e'], 3, .37), 6, 33), [3, 2.6]; T['oldwall'] = noise(noise(Image.new('RGB', (256, 256), hx('#c9c8c2')), 5, 34), 9, 35, 6), [7, 7]
    a, cell = atlas(); T['sign'] = a, [1, 1]; o = {}
    from shopsigns import shop_atlas
    a2, c2 = shop_atlas(); T.update({f'shopsign{i}': (p, [1, 1]) for i, p in enumerate(a2)}); cell.update({k: (f'shopsign{p}', x / 1024, y / 1024, (x + w) / 1024, (y + h) / 1024) for k, (p, x, y, w, h) in c2.items()})
    for k, (im, t) in T.items(): b = io.BytesIO(); im.save(b, 'WEBP', quality=88, method=4, exact=True); o[k] = (b.getvalue(), t)
    return o, cell

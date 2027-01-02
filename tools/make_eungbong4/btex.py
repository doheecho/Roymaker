# 무늬와 간판. 외벽은 카카오 로드뷰(2026.07, 단지 안쪽은 2010~2015) 색·창 배치를 보고 그렸다. 상표 그림은 넣지 않고 글자만 — eungbong4_sign_editor.html에서 이미지로 바꾼다
import io, os, sys, random, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.append(os.path.join(H_, '../make_xi'))
import tex as XT
noise, blocks, hx = XT.noise, XT.blocks, XT.hx; NF = '/usr/share/fonts/opentype/noto/NotoSansCJK-%s.ttc'
font = lambda k, z: ImageFont.truetype(NF % ('Bold' if k in ('g7', 'n7', 'ng') else 'Black'), z, index=1)
mixc = lambda a, b, t: tuple(int(x + (y - x) * t) for x, y in zip(hx(a) if isinstance(a, str) else a, hx(b) if isinstance(b, str) else b))
SS = 2                                                  # 크게 그려 줄인다
def glassp(d, x0, y0, x1, y1, R, teal=.6, fr='#dfe2e1', n=2, lw=3):      # 창 한 짝: 틀 + 유리 n장(비침·커튼)
    d.rectangle((x0, y0, x1, y1), fill=hx(fr)); w = (x1 - x0 - lw) / n
    for i in range(n):
        a, b = x0 + lw + i * w, x0 + (i + 1) * w; t = R.random(); c = mixc('#54656b', '#79b9b1' if t < teal else '#8ba1aa', R.uniform(.3, .95)); d.rectangle((a, y0 + lw, b, y1 - lw), fill=c)
        d.polygon([(a, y0 + lw), (a + w * .55, y0 + lw), (a, y0 + lw + (y1 - y0) * .6)], fill=mixc(c, '#cfe2e4', .22)); R.random() < .35 and d.rectangle((a, y0 + lw, b, y0 + lw + (y1 - y0) * R.uniform(.2, .8)), fill=mixc(c, '#d9d5c8', R.uniform(.25, .6)))
def grime(im, s, k=2): return noise(noise(im, k, s), 3, s + 1, 6)
CW, CH, NC, NR = 512, 168, 4, 6                         # 한 칸 = 한 세대 폭 × 한 층(2.7m)
def sheet(fn, seed):
    A = Image.new('RGB', (CW * NC, CH * NR)); R = random.Random(seed)
    for j in range(NR):
        for i in range(NC): c = Image.new('RGB', (CW * SS, CH * SS)); fn(ImageDraw.Draw(c), CW * SS, CH * SS, R); A.paste(c.resize((CW, CH), Image.LANCZOS), (i * CW, j * CH))
    return grime(A, seed)
def front(wall, panel, teal, fr='#e6e8e6', rail='#8d9496', room='#00000000'):      # 앞면: 왼쪽 0~.56 거실 발코니(튀어나온 부분), 오른쪽 .56~1 방 창
    def f(d, W, H, R):
        d.rectangle((0, 0, W, H), fill=hx(wall)); b = .56 * W
        d.rectangle((0, 0, b, H), fill=hx(panel)); glassp(d, 10, .16 * H, b - 10, .80 * H, R, teal, fr, 4, 7)
        for x in range(18, int(b - 14), 15): d.line((x, .56 * H, x, .84 * H), fill=hx(rail), width=3)
        d.rectangle((8, .545 * H, b - 8, .565 * H), fill=hx(rail)); d.rectangle((8, .835 * H, b - 8, .855 * H), fill=hx(rail)); d.rectangle((0, .90 * H, b, H), fill=mixc(panel, '#000000', .1))
        glassp(d, b + .10 * W, .22 * H, W - .07 * W, .74 * H, R, teal, fr, 2 if R.random() < .7 else 3, 7); d.rectangle((b, .955 * H, W, H), fill=mixc(wall, '#000000', .1))
        if R.random() < .3: x = b + .12 * W; [d.line((x + k, .5 * H, x + k, .78 * H), fill=hx(rail), width=3) for k in range(0, int(.24 * W), 16)]
    return f
def back(wall, panel, teal, fr='#e6e8e6'):              # 계단실형 뒷면: 부엌·욕실·작은방 창
    def f(d, W, H, R):
        d.rectangle((0, 0, W, H), fill=hx(wall)); d.rectangle((.36 * W, 0, .60 * W, H), fill=hx(panel)); glassp(d, .05 * W, .24 * H, .29 * W, .72 * H, R, teal, fr, 2, 7); glassp(d, .43 * W, .28 * H, .53 * W, .56 * H, R, teal * .5, fr, 1, 7); glassp(d, .68 * W, .22 * H, .94 * W, .72 * H, R, teal, fr, 2, 7)
        d.line((0, H - 4, W, H - 4), fill=mixc(wall, '#000000', .18), width=5)
    return f
def corr(wall):                                         # 복도 안쪽 벽: 현관문 + 쇠살 창
    def f(d, W, H, R):
        d.rectangle((0, 0, W, H), fill=mixc(wall, '#000000', .24)); d.rectangle((0, 0, W, .1 * H), fill=mixc(wall, '#000000', .5)); x = .08 * W; d.rectangle((x, .2 * H, x + .13 * W, H), fill=hx(R.choice(['#7c6a58', '#6d7478', '#5d6a6a', '#8a7a66']))); d.ellipse((x + .11 * W, .6 * H, x + .122 * W, .65 * H), fill=hx('#d8c890'))
        for a, b in ((.30, .50), (.64, .86)): glassp(d, a * W, .28 * H, b * W, .66 * H, R, .3, '#c9ccca', 2, 7); [d.line((k, .27 * H, k, .67 * H), fill=hx('#d5d7d6'), width=4) for k in range(int(a * W), int(b * W), 15)]
    return f
STY = {  # 단지마다: 앞·뒤 벽, 창 둘레 판, 청록 유리 비율
 'A': dict(wall='#edebe4', panel='#dcdad2', teal=.75), 'H': dict(wall='#e9e7e1', panel='#dfe0dd', teal=.55), 'D': dict(wall='#eceae6', panel='#d9dad8', teal=.5), 'B': dict(wall='#dedbd4', panel='#c9c6c2', teal=.7)}
def tile_stone(w, h, base, cs, nx, ny, s, lw=3, off=.5): return noise(noise(blocks(w, h, nx, ny, base, cs, lw, off), 7, s), 5, s + 1, 5)
def deckstone(s=256):                                   # 신동아 옹벽: 가로 석 줄 / 세로 석 줄 무늬가 번갈아 찍힌 베이지 콘크리트
    im = Image.new('RGB', (s * 2, s * 2), hx('#b9ada0')); d = ImageDraw.Draw(im); R = random.Random(3); n = 4; c = s * 2 // n
    for j in range(n):
        for i in range(n):
            for k in range(3):
                q = hx(R.choice(['#cfc4b8', '#c8bdb1', '#d5cabe', '#c3b7ab'])); a = c / 3; r = (i * c + 3, j * c + k * a + 3, (i + 1) * c - 4, j * c + (k + 1) * a - 4) if (i + j) % 2 else (i * c + k * a + 3, j * c + 3, i * c + (k + 1) * a - 4, (j + 1) * c - 4); d.rectangle(r, fill=q); d.line((r[0], r[1], r[2], r[1]), fill=mixc(q, '#ffffff', .35), width=3); d.line((r[0], r[3], r[2], r[3]), fill=mixc(q, '#000000', .3), width=3)
    return noise(noise(im, 6, 5), 7, 6, 7)
def rubble(base, cs, s, seed, w=512):                   # 둥근 막돌
    im = Image.new('RGB', (w, w), hx(base)); d = ImageDraw.Draw(im); R = random.Random(seed); n = int(w / s)
    for j in range(n + 1):
        for i in range(n + 1):
            x, y = (i + .5 * (j % 2)) * s + R.uniform(-.16, .16) * s, j * s + R.uniform(-.16, .16) * s; a, b = s * R.uniform(.44, .62), s * R.uniform(.38, .54); c = hx(R.choice(cs))
            for dx in (-w, 0, w):
                for dy in (-w, 0, w):
                    if -s < x + dx < w + s and -s < y + dy < w + s: P = [(x + dx + a * np.cos(t) * (1 + .12 * np.sin(3 * t + i)), y + dy + b * np.sin(t)) for t in np.linspace(0, 6.28, 11)]; d.polygon(P, fill=c); d.line(P[5:9], fill=mixc(c, '#ffffff', .25), width=3)
    return noise(im, 9, seed)
def ivy(w=512):
    im = noise(noise(Image.new('RGB', (w, w), hx('#3f5a2c')), 20, 31), 14, 32, 3); d = ImageDraw.Draw(im); R = random.Random(4)
    for _ in range(900): x, y, r = R.uniform(0, w), R.uniform(0, w), R.uniform(5, 12); c = hx(R.choice(['#4f7336', '#5d8340', '#41622d', '#6d9149', '#36522a'])); d.polygon([(x, y - r), (x + r * .8, y), (x, y + r), (x - r * .8, y)], fill=c)
    return im
# ── 간판 ── 이름: (폭, 높이, 바탕, [(글자, 색, 글꼴, 가운데 x, 가운데 y, 높이 비율)])
T = lambda t, c, f='g9', cx=.5, cy=.5, h=.6: (t, c, f, cx, cy, h)
SG = {}
def S_(k, w, h, bg, *tx): SG[k] = (w, h, bg, list(tx))
for n in '1234': S_('A' + n, 360, 420, None, T('신동아', '#2f7fb8', 'g9', .5, .3, .24), T(n, '#4a4d52', 'n9', .5, .72, .34))
for n in range(101, 110): S_('H%d' % n, 420, 360, None, T('현대', '#4a4a4c', 'g9', .5, .3, .34), T(str(n), '#3b3b3d', 'n7', .5, .74, .3))
for n in (101, 102, 103): S_('D%d' % n, 300, 620, None, T('대림', '#e9edf2', 'g7', .5, .3, .15), T(str(n), '#e9edf2', 'n7', .5, .48, .15)); S_('Dv%d' % n, 170, 700, None, *[T(c, '#cfd6de', 'n7', .5, .08 + .168 * i, .13) for i, c in enumerate('DAELIM')])
for n in range(101, 109): S_('B%d' % n, 360, 420, None, T('신동아', '#f0f0ee', 'g9', .5, .34, .24), T(str(n), '#f0f0ee', 'n7', .5, .72, .22))
S_('zion', 1000, 190, None, T('시온성교회', '#3f6fc0', 'g9', .5, .5, .8)); S_('Astone', 620, 260, None, T('응봉', '#f0ece2', 'ng', .5, .28, .3), T('신동아아파트', '#f0ece2', 'ng', .5, .7, .36)); S_('Agate', 230, 700, '#2f62b8', T('응봉', '#ffffff', 'g9', .5, .14, .13), *[T(c, '#ffffff', 'g9', .5, .32 + .12 * i, .1) for i, c in enumerate('신동아아파')], T('트', '#ffffff', 'g9', .5, .92, .1))
S_('police', 760, 170, '#2a56a8', T('응봉파출소', '#ffffff', 'g9', .5, .5, .62)); S_('ashop1', 900, 170, '#3a6fb0', T('신동아부동산', '#ffffff')); S_('ashop2', 900, 170, '#2f8a5a', T('신동아마트', '#fdf7d8')); S_('ashop3', 900, 170, '#35302e', T('세탁 · 수선', '#f0e0c0'))
S_('hsg', 980, 170, None, T('현대종합상가', '#8a857c', 'g9', .5, .5, .78)); S_('hsg2', 1000, 130, None, T('현대종합상가', '#4a4d48', 'g7', .5, .5, .8)); S_('inc', 1000, 130, None, T('INCELLDERM', '#4a4a4a', 'n9', .5, .5, .8)); S_('inte', 520, 100, '#f2efe6', T('인테리어', '#5a5550', 'g9', .5, .5, .7)); S_('sauna', 700, 150, None, T('현대사우나', '#d8452e', 'do', .5, .5, .86)); S_('cu', 900, 130, '#ffffff', T('CU', '#6a3a9a', 'n9', .5, .5, .9))
S_('sdfc', 1000, 140, '#3f8f68', T('성동FC', '#f5d84a', 'do', .17, .5, .6), T('함께 성장하는 축구클럽', '#ffffff', 'do', .64, .5, .42)); S_('kkum', 1000, 130, None, T('꿈누리터', '#e0872e', 'do', .5, .5, .86)); S_('root', 1000, 110, None, T('ROOT STUDY CAFE', '#e2532e', 'n9', .5, .5, .84)); S_('papa', 900, 170, '#2a2624', T('파파쿡 김밥', '#f0a640', 'do', .5, .5, .66)); S_('hair', 700, 140, '#e8e0cf', T('헤어샵', '#6a4a3a', 'g9', .5, .5, .66))
S_('mega', 1000, 190, '#f7d417', T('MEGA MGC COFFEE', '#3a2a1e', 'n9', .5, .5, .44)); S_('smg', 1000, 180, '#1f6fc0', T('새마을금고', '#ffffff', 'g9', .5, .5, .62)); S_('top', 900, 190, '#242424', T('탑 인테리어', '#f4f4f0', 'g9', .5, .5, .5)); S_('donga', 900, 170, '#8f2a3a', T('동아 부동산', '#ffffff', 'g9', .5, .5, .58)); S_('prism', 900, 140, '#e9f1f8', T('프리즘 학원', '#2f6fb8', 'do', .5, .5, .76)); S_('eng', 800, 120, None, T('ENGLISH', '#4a4a46', 'n9', .5, .5, .86)); S_('yeong', 260, 260, '#2f3f8a', T('영어', '#ffffff', 'g9', .5, .5, .42)); S_('suhak', 260, 260, '#2a8ad0', T('수학', '#ffffff', 'g9', .5, .5, .42)); S_('hall', 900, 150, '#f0c52e', T('현대반찬 · 떡방앗간', '#4a2a1a', 'do', .5, .5, .6))
S_('chun', 900, 170, None, T('천성교회', '#c9a24a', 'g9', .5, .5, .84)); S_('eungbong', 1000, 200, None, T('응봉대림아파트', '#c9a85a', 'g9', .5, .5, .8)); S_('bpark', 900, 150, '#3a5f8a', T('신동아아파트 주차장', '#ffffff', 'g9', .5, .5, .56)); S_('bgate', 900, 170, '#3f4f5f', T('행당 신동아아파트', '#ffffff', 'g9', .5, .5, .6)); S_('dshop', 900, 160, '#4a7a5a', T('대림상가', '#ffffff', 'g9', .5, .5, .66)); S_('dmart', 900, 160, '#c8452e', T('대림마트', '#fff6dc', 'g9', .5, .5, .66))
SHOP = {'A': '응봉 신동아 동 이름', 'H': '금호현대 동 이름', 'D': '대림2차 동 이름', 'B': '행당 신동아 동 이름'}
def sname(k): return ' '.join(t[0] for t in SG[k][3])[:26] if k[0] != 'D' or k[1] != 'v' else 'DAELIM(세로)'
def drawn(v, z):
    w, h, bg, tx = v; w, h = round(w * z), round(h * z); im = Image.new('RGBA', (w, h), (*hx(bg), 255) if bg else (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for t, c, f, cx, cy, q in tx:
        s = max(6, int(h * q)); F = font(f, s); l, a, r, b = d.textbbox((0, 0), t, font=F)
        while r - l > w * .95 and s > 6: s -= 1; F = font(f, s); l, a, r, b = d.textbbox((0, 0), t, font=F)
        d.text((cx * w - (l + r) / 2, cy * h - (a + b) / 2), t, font=F, fill=(*hx(c), 255))
    return im
def atlas(D=1024):
    pages, cell, free = [], {}, []
    for k, v in sorted(SG.items(), key=lambda t: (-t[1][0] * t[1][1], t[0])):
        im = drawn(v, .5); w2, h2 = im.size; W2, H2 = w2 + 6, h2 + 6; fit = [f for f in free if f[3] >= W2 and f[4] >= H2]
        if not fit: pages.append(Image.new('RGBA', (D, D), (0, 0, 0, 0))); f = (len(pages) - 1, 4, 4, D - 4, D - 4); free.append(f); fit = [f]
        f = min(fit, key=lambda f: (min(f[3] - W2, f[4] - H2), f)); free.remove(f); p, x, y, a, b = f
        free += [(p, x + W2, y, a - W2, H2), (p, x, y + H2, a, b - H2)] if a - W2 < b - H2 else [(p, x + W2, y, a - W2, b), (p, x, y + H2, W2, b - H2)]; pages[p].paste(im, (x, y)); cell[k] = (p, x, y, w2, h2)
    return pages, cell
SHOPC = {}
def textures():
    T = {}; f = lambda c: Image.new('RGB', (256, 256), hx(c))
    for k, s in STY.items(): T['front' + k] = sheet(front(**s), 11 + ord(k)), [1, 1]; T['back' + k] = sheet(back(**s), 31 + ord(k)), [1, 1]; T['corr' + k] = sheet(corr(s['wall']), 51 + ord(k)), [1, 1]
    q = Image.new('RGB', (256, 168), hx('#d9d7d0')); d = ImageDraw.Draw(q); glassp(d, 40, 36, 216, 120, random.Random(2), .3, '#cfd2d0', 3, 4); T['stairw'] = grime(q, 7), [1, 1]
    q = Image.new('RGB', (256, 256), hx('#d5d2ca')); d = ImageDraw.Draw(q); d.rectangle((14, 30, 242, 256), fill=hx('#8f9496')); [d.rectangle((a, 42, a + 46, 250), fill=hx(c)) for a, c in ((22, '#3c474c'), (74, '#4a575c'), (126, '#455257'), (178, '#39444a'))]; [d.rectangle((a + 38, 130, a + 42, 170), fill=hx('#d8dadb')) for a in (22, 126)]; T['door'] = grime(q, 9), [1, 1]
    T['asphalt'] = noise(noise(f('#63646a'), 9, 1), 3, 2, 3), [7, 7]; T['redroad'] = noise(noise(f('#8c3b36'), 8, 3), 4, 4, 4), [7, 7]; T['blueway'] = noise(noise(f('#3f7fb4'), 7, 5), 4, 6, 4), [6, 6]; T['grass'] = noise(noise(f('#55713a'), 13, 4), 4, 5, 3), [7, 7]; T['conc'] = noise(noise(f('#b4b1a9'), 6, 7), 6, 8, 6), [6, 6]; T['curb'] = noise(f('#bbb8b1'), 5, 13), [2, 2]
    T['paver'] = noise(blocks(256, 256, 8, 8, '#8d6a60', ['#b0857a', '#a87d72', '#b98f84', '#a08078'], 2, .5), 4, 41), [3, 3]; T['rubberb'] = noise(f('#3f7f9a'), 7, 44), [9, 9]; T['rbrick'] = noise(blocks(256, 256, 8, 16, '#8a5a50', ['#a4564a', '#9a4d42', '#b0625a', '#8f463c'], 2, .5), 5, 45), [1.9, 1.25]
    T['deckst'] = deckstone(), [3.2, 3.2]; T['gblock'] = tile_stone(512, 512, '#55534e', ['#8b877e', '#7f7b73', '#96928a', '#8a8479', '#7a766d'], 8, 10, 61), [5.6, 4.2]; T['bblock'] = tile_stone(512, 512, '#7d766a', ['#b9ad9b', '#aea28f', '#c2b7a6', '#a79b89', '#b6a894'], 6, 10, 63, 3, .37), [5.4, 4.2]
    T['rubst'] = rubble('#5b5144', ['#a8926f', '#9a8565', '#b7a17c', '#8c7759', '#a39a86', '#c0ad8a'], 46, 21), [4.4, 4.4]; T['ivy'] = ivy(), [3.4, 3.4]; T['hex'] = noise(Image.fromarray(np.where(((np.add.outer(np.arange(256) // 32, np.arange(256) // 32)) % 2)[..., None] > 0, np.array(hx('#b88a84'), np.uint8), np.array(hx('#c9c3b6'), np.uint8)).astype(np.uint8)), 6, 71), [2.4, 2.4]
    q = f('#8f9aa4'); d = ImageDraw.Draw(q); [d.rectangle((0, y, 256, y + 3), fill=hx('#6c7680')) for y in range(0, 256, 16)]; T['grayp'] = noise(q, 4, 73), [6, 4.5]
    q = Image.new('RGB', (256, 256), hx('#c5cacd')); d = ImageDraw.Draw(q); [(d.rectangle((x, 0, x + 6, 256), fill=hx('#9ba1a5')), d.rectangle((x + 7, 0, x + 10, 256), fill=hx('#dfe3e5'))) for x in range(0, 256, 16)]; T['corrug'] = noise(q, 3, 75), [2.4, 2.4]
    for k, c in (('roofA', '#4f9478'), ('roofH', '#d9dad6'), ('roofD', '#a39689')): T[k] = noise(noise(f(c), 5, 16), 8, 17, 7), [12, 12]
    q = Image.new('RGB', (256, 160), hx('#c6beb0')); d = ImageDraw.Draw(q); glassp(d, 20, 24, 236, 138, random.Random(8), .2, '#8d9294', 2, 6); T['swin'] = grime(q, 77), [1, 1]; q = Image.new('RGB', (512, 192), hx('#3a3836')); d = ImageDraw.Draw(q); R = random.Random(5)
    for i in range(4): x = i * 128; d.rectangle((x + 5, 6, x + 123, 188), fill=hx(('#4c5c60', '#5b6c6e', '#43525a', '#667577')[i])); d.polygon([(x + 5, 6), (x + 70, 6), (x + 5, 120)], fill=hx('#7a8c8e')); [d.rectangle((x + R.uniform(8, 96), 186 - R.uniform(10, 60), x + R.uniform(100, 120), 186), fill=hx(R.choice(['#8d7f58', '#7d5a52', '#a5a59c', '#5f7a86']))) for _ in range(3)]
    T['store'] = noise(q, 3, 78), [6, 3]
    q = Image.new('RGB', (128, 128), (150, 150, 150)); d = ImageDraw.Draw(q); R = random.Random(6); [d.ellipse((x, y, x + R.uniform(4, 9), y + R.uniform(3, 7)), fill=(v, v, v)) for x, y, v in [(R.uniform(-5, 128), R.uniform(-5, 128), R.choice([255, 225, 190, 120, 105])) for _ in range(420)]]; T['leaf'] = q, [2, 2]
    def grid(c, n, top=8, W=256, H=96): q = Image.new('RGBA', (W, H), (*hx(c), 0)); d = ImageDraw.Draw(q); [d.rectangle((x, 4, x + 5, H), fill=(*hx(c), 255)) for x in range(2, W, W // n)]; d.rectangle((0, 2, W, 2 + top), fill=(*hx(c), 255)); d.rectangle((0, H - 16, W, H - 8), fill=(*hx(c), 255)); return q
    T['gfence'] = grid('#3f8f5a', 16), [3, 1.2]; T['bfence'] = grid('#2c3f46', 16), [3, 1.2]; T['wfence'] = grid('#e4e6e3', 2, 10), [3, 1.0]
    q = Image.new('RGBA', (256, 96), (226, 228, 225, 0)); d = ImageDraw.Draw(q); [d.rectangle((0, y, 256, y + 12), fill=(226, 228, 225, 255)) for y in (4, 36, 68)]; d.rectangle((120, 0, 136, 96), fill=(226, 228, 225, 255)); T['wfence'] = q, [2.2, 1.0]
    q = Image.new('RGBA', (256, 256), (160, 166, 166, 0)); d = ImageDraw.Draw(q); [(d.line((x, 0, x + 256, 256), fill=(160, 166, 166, 255), width=3), d.line((x + 256, 0, x, 256), fill=(160, 166, 166, 255), width=3)) for x in range(-256, 257, 32)]; d.rectangle((0, 0, 256, 7), fill=(150, 156, 156, 255)); d.rectangle((0, 0, 6, 256), fill=(150, 156, 156, 255)); T['mesh'] = q, [2.4, 1.6]
    o = {}
    for k, (im, s) in T.items(): b = io.BytesIO(); im.save(b, 'WEBP', quality=72 if im.width > 1500 else 86, method=6, exact=True); o[k] = (b.getvalue(), s)
    pg, c = atlas(); SHOPC.update(c)
    for n, m in enumerate(pg): b = io.BytesIO(); m.save(b, 'PNG'); o[f'shopsign{n}'] = (b.getvalue(), [1, 1])
    return o, {k: (f'shopsign{p}', x / 1024, y / 1024, (x + w) / 1024, (y + h) / 1024) for k, (p, x, y, w, h) in c.items()}
MASKS = {'gfence', 'bfence', 'wfence', 'mesh'}
if __name__ == '__main__':
    o, c = textures(); print({k: len(v[0]) // 1024 for k, v in o.items()}); W = [Image.open(io.BytesIO(o[k][0])).convert('RGB') for k in ('frontA', 'backA', 'corrB', 'deckst', 'gblock', 'bblock', 'rubst', 'hex', 'ivy', 'store', 'swin')]; A = Image.new('RGB', (1900, 1300), (90, 90, 90)); x = y = h = 0
    for m in W:
        m = m.crop((0, 0, 1024, 504)).resize((620, 305)) if m.width > 1024 else m.resize((300, int(300 * m.height / m.width)))
        if x + m.width > 1900: x, y, h = 0, y + h + 8, 0
        A.paste(m, (x, y)); x += m.width + 8; h = max(h, m.height)
    g = Image.open(io.BytesIO(o['shopsign0'][0])); B = Image.new('RGB', g.size, (120, 130, 140)); B.paste(g, (0, 0), g); A.paste(B.resize((640, 640)), (1250, 640)); A.save('/home/claude/w/tex.png')

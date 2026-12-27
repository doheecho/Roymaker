# 무늬: 청계벽산 도구의 무늬에 이 단지에서 쓰는 돌·벽돌·창을 더한다
import sys, os, io, importlib.util
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_)
_s = importlib.util.spec_from_file_location('ctex', os.path.join(H_, '../make_cheonggye/tex.py')); t = importlib.util.module_from_spec(_s); _s.loader.exec_module(t)
from signs import shop_atlas
Image, ImageDraw, hx, noise, blocks, R = t.Image, t.ImageDraw, t.hx, t.noise, t.blocks, t.R
def planks(cs, w=256, h=256, n=9, gap='#3f3936'):
    im = Image.new('RGB', (w, h), hx(gap)); d = ImageDraw.Draw(im)
    for i in range(n): y = i * h / n; d.rectangle((0, y + 2, w, y + h / n - 3), fill=hx(cs[i * 5 % len(cs)]))
    return noise(im, 4, 71)
def apt(w=256, h=256):                                  # 한 칸 = 폭 5.2m, 한 층 2.95m: 회색 석재 + 난간 창
    im = blocks(w, h, 4, 3, '#5c5d63', ['#77787f', '#72737a', '#7b7c83'], 2, .5); d = ImageDraw.Draw(im); d.rectangle((30, 62, 176, 196), fill=hx('#e8eaec'))
    for i in range(3): d.rectangle((37 + i * 46, 69, 78 + i * 46, 189), fill=hx(('#5fa3a8', '#4b8b92', '#6d7a80')[i]))
    for x in range(26, 184, 9): d.rectangle((x, 142, x + 2, 206), fill=hx('#d8dadc'))
    d.rectangle((24, 138, 186, 143), fill=hx('#e4e6e8')); d.rectangle((24, 204, 186, 209), fill=hx('#d0d2d4')); d.rectangle((206, 84, 240, 138), fill=hx('#e8eaec')); d.rectangle((211, 89, 235, 133), fill=hx('#55858c')); return noise(im, 3, 72)
def shopg(w=512, h=256):
    im = Image.new('RGB', (w, h), hx('#26282b')); d = ImageDraw.Draw(im)
    for i in range(4):
        x = i * 128; d.rectangle((x + 6, 8, x + 122, 250), fill=hx(('#46585c', '#54686a', '#3d4d52', '#5e6f6c')[i])); d.polygon([(x + 6, 8), (x + 66, 8), (x + 6, 150)], fill=hx(('#5b6f73', '#6a7f80', '#4e6166', '#748683')[i])); d.rectangle((x + 20, 30, x + 100, 36), fill=hx('#e9ddb0'))
        for k in range(5): a = x + R.uniform(10, 100); d.rectangle((a, 200 - R.uniform(0, 50), a + R.uniform(8, 18), 246), fill=hx(R.choice(['#7d5a52', '#8d7f58', '#9a9a92', '#5f7a86', '#64806a'])))
    d.rectangle((0, 246, w, h), fill=hx('#77736c')); return noise(im, 3, 73)
def band(w=512, h=128):                                 # 띠창 3칸 + 세로 갤러리
    im = Image.new('RGB', (w, h), hx('#6b6865')); d = ImageDraw.Draw(im)
    for i in range(3): d.rectangle((6 + i * 122, 6, 122 + i * 122, 122), fill=hx('#8fa3ad' if i % 2 else '#7f959f')); d.polygon([(6 + i * 122, 6), (80 + i * 122, 6), (6 + i * 122, 100)], fill=hx('#a9bac2'))
    for y in range(4, 128, 17): d.rectangle((376, y, 506, y + 10), fill=hx('#8b8885')); d.rectangle((376, y + 10, 506, y + 13), fill=hx('#3f3d3b'))
    return noise(im, 2, 74)
def mural(w=1024, h=192):
    im = Image.new('RGB', (w, h), hx('#6d6966')); d = ImageDraw.Draw(im); x, y = 40, 30
    for i in range(9): d.line((x, y, x + 50, y), fill=(235, 235, 232), width=7); d.line((x + 50, y, x + 50, y + 13), fill=(235, 235, 232), width=7); x += 50; y += 13
    q = t.random.Random(4)
    for i in range(17): a, b = 50 + i * 56, 26 + (i % 5) * 26 + q.uniform(-6, 6); c = hx(('#d8563f', '#e8a13a', '#f0c94a', '#4a78c2', '#58a08a', '#c86a9a')[i % 6]); d.ellipse((a, b, a + 16, b + 16), fill=c); d.polygon([(a - 8, b + 48), (a + 8, b + 12), (a + 28, b + 44)], fill=c); d.line((a + 4, b + 40, a - 10, b + 66), fill=c, width=8); d.line((a + 18, b + 40, a + 30, b + 64), fill=c, width=8)
    return noise(im, 3, 75)
def textures():
    T = {k: t.tiles()[k] for k in ()}
    base = Image.new('RGB', (256, 256), hx('#68686b')); T['asphalt'] = noise(noise(base, 9, 1), 3, 2, 3), [7, 7]; T['park'] = t.park(), [2.45, 5]
    T['grass'] = noise(noise(Image.new('RGB', (256, 256), hx('#55713a')), 13, 4), 4, 5, 3), [7, 7]; T['paver'] = noise(blocks(256, 256, 8, 4, '#8f8d88', ['#b9b6b0', '#adaaa4', '#c2bfb8', '#a5a29c']), 4, 7), [3, 3]
    T['deckpave'] = noise(blocks(256, 256, 8, 8, '#7d7a75', ['#a19d96', '#97938c', '#aba79f', '#8f8b85', '#a89c8a'], 2, 0), 4, 41), [4, 4]
    T['yblock'] = noise(blocks(256, 256, 12, 6, '#8c7a55', ['#c0a570', '#b59a66', '#c9b07c', '#ab8f5e'], 2), 4, 42), [2.4, 2.4]; T['redbrick'] = noise(blocks(256, 256, 12, 6, '#7d5a4a', ['#b27a5e', '#a86f55', '#bb8468', '#9f664d'], 2), 4, 43), [2.4, 2.4]
    for k, c1, c2, s in (('rubber', '#c96a4a', '#d8a04a', 44), ('rubberb', '#2f7fa8', '#4aa8a0', 45)):
        im = Image.new('RGB', (256, 256), hx(c1)); d = ImageDraw.Draw(im); d.ellipse((40, 60, 200, 190), fill=hx(c2)); d.ellipse((150, 10, 250, 90), fill=hx('#e2c65a' if s == 45 else '#7fae6a')); T[k] = noise(im, 7, s), [9, 9]
    T['gstone'] = noise(noise(blocks(512, 512, 8, 4, '#4f4b48', ['#7f7a76', '#79746f', '#85807b', '#75706c'], 3, 0), 6, 46), 5, 47, 4), [4.8, 4.8]          # 상가·옹벽 회갈색 화강석
    T['bstone'] = noise(blocks(256, 256, 4, 4, '#1f1f22', ['#38373a', '#343337', '#3d3c40', '#302f33'], 2, 0), 7, 48), [2.4, 2.4]; T['lstone'] = noise(blocks(256, 256, 6, 4, '#8d8a84', ['#b8b5ae', '#b1aea7', '#beb bb4'.replace(' ', ''), '#aba8a1'], 3, 0), 4, 49), [4.8, 3.6]
    T['wstone'] = noise(blocks(256, 256, 2, 4, '#9ea0a2', ['#d3d5d6', '#cdcfd0', '#d8dadb'], 3, 0), 3, 50), [4.8, 4.8]
    q = Image.new('RGB', (128, 128), hx('#8a5648')); d = ImageDraw.Draw(q); [(d.rectangle((0, y, 128, y + 2), fill=hx('#5e382f')), d.rectangle((0, y + 3, 128, y + 5), fill=hx('#a06a59'))) for y in range(0, 128, 8)]; T['brickh'] = noise(q, 4, 51), [2.6, 2.6]
    T['wood'] = planks(['#8f8178', '#867870', '#978a81', '#7d7068', '#8b7d74']), [3, 1.9]; T['rib'] = noise(Image.fromarray(t.np.tile(t.np.where((t.np.arange(128) % 8 < 3)[None, :, None], t.np.array([120, 112, 96]), t.np.array([158, 150, 132])), (128, 1, 1)).astype(t.np.uint8)), 5, 52), [2.4, 2.4]
    T['aptb'] = apt(), [5.2, 2.95]; T['front'] = shopg(), [6, 2.7]; T['bandwin'] = band(), [5.6, 1.5]; T['mural'] = mural(), [16, 3]
    T['curb'] = noise(Image.new('RGB', (64, 64), hx('#b5b3ad')), 5, 13), [2, 2]; T['roofg'] = noise(noise(Image.new('RGB', (256, 256), hx('#3f7f63')), 5, 16), 7, 17, 7), [12, 12]
    T['ramp'] = noise(Image.fromarray(t.np.tile(t.np.where((t.np.arange(128) % 16 < 5)[:, None, None], t.np.array([92, 92, 95]), t.np.array([124, 124, 126])), (1, 128, 1)).astype(t.np.uint8)), 6, 20), [2, 2]; T['hump'] = t.stripes('#ecece6', '#e2b437', 256, 128, 8, 50), [6, 2.6]
    T['rail'] = t.rail(col=(58, 56, 56)), [4, 1]; T['fence'] = t.rail(col=(70, 62, 58), n=26), [4, 1.1]; T['gfence'] = t.rail(col=(74, 150, 66), n=44), [4, 1.8]
    q = Image.new('RGB', (128, 128), (150, 150, 150)); d = ImageDraw.Draw(q); [d.ellipse((x, y, x + R.uniform(4, 9), y + R.uniform(3, 7)), fill=(v, v, v)) for x, y, v in [(R.uniform(-5, 128), R.uniform(-5, 128), R.choice([255, 225, 190, 120, 105])) for _ in range(420)]]; T['leaf'] = q, [2, 2]
    # 주민센터: 고동색 사이딩 · 흰 석재 · 노출콘크리트풍 판 · 금속판 · 유리(8×8칸)
    q = Image.new('RGB', (512, 512), hx('#2f211f')); d = ImageDraw.Draw(q); rr = t.random.Random(8)
    for y in range(0, 512, 16):
        c = hx(rr.choice(['#5b423c', '#543b36', '#624740', '#4d3632', '#5e443d'])); d.rectangle((0, y + 3, 512, y + 15), fill=c); d.line((0, y + 4, 512, y + 4), fill=tuple(min(255, v + 16) for v in c))
        for _ in range(5): a = rr.uniform(0, 500); l_ = rr.uniform(8, 46); d.line((a, y + rr.randrange(5, 14), a + l_, y + rr.randrange(5, 14)), fill=hx(rr.choice(['#7a5f57', '#8c746c', '#45302c', '#6e544c'])), width=1)
    T['jwood'] = noise(q, 5, 81), [4.2, 4.2]; T['jstone'] = noise(noise(blocks(512, 512, 8, 4, '#a5a19f', ['#d2cdcb', '#cbc6c4', '#d8d3d0', '#cec9c7'], 2, .5), 3, 82), 3, 83, 5), [5.6, 5.0]
    T['jconc'] = noise(noise(blocks(512, 512, 4, 2, '#96969a', ['#c6c5c6', '#bebdbf', '#cccbcb'], 2, 0), 4, 84), 5, 85, 7), [5.4, 5.0]; T['jpanel'] = noise(blocks(256, 256, 4, 4, '#8b97a3', ['#c3ccd6', '#bbc5d0', '#cad2da'], 2, 0), 2, 86), [4.0, 4.0]
    T['jroof'] = noise(Image.new('RGB', (128, 128), hx('#6f8a74')), 6, 87), [6, 6]
    for k, cs, seed in (('jglass', ['#7fa6a6', '#8bb0af', '#739a9d', '#9abbb9', '#6a9094', '#86a9ad', '#a9c4c2'], 88), ('jglassd', ['#3d4d55', '#46575e', '#35444c', '#506168'], 89)):
        q = Image.new('RGB', (512, 512), hx('#aab1b4')); d = ImageDraw.Draw(q); rr = t.random.Random(seed)
        for i in range(8):
            for j in range(8):
                x, y = i * 64, j * 64; c = hx(rr.choice(cs)); d.rectangle((x + 3, y + 3, x + 60, y + 60), fill=c); d.polygon([(x + 3, y + 3), (x + 40, y + 3), (x + 3, y + 46)], fill=tuple(min(255, v + 14) for v in c))
                if rr.random() < .3: d.rectangle((x + 3, y + 3, x + 60, y + rr.randrange(18, 44)), fill=tuple(min(255, v + 26) for v in c))
        T[k] = noise(q, 2, seed + 10), [8, 8]
    cell = {}; pg, c2 = shop_atlas(); T.update({f'shopsign{i}': (p, [1, 1]) for i, p in enumerate(pg)}); cell.update({k: (f'shopsign{p}', x / 1024, y / 1024, (x + w) / 1024, (y + h) / 1024) for k, (p, x, y, w, h) in c2.items()}); o = {}
    for k, (im, s) in T.items(): b = io.BytesIO(); im.save(b, 'PNG' if k.startswith('shopsign') else 'WEBP', **({} if k.startswith('shopsign') else dict(quality=88, method=4, exact=True))); o[k] = (b.getvalue(), s)
    return o, cell, c2

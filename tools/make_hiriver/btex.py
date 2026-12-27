# 무늬와 간판. 상호·전화번호만 일반 글꼴로 쓴다(로고 도안은 넣지 않는다 — hiriver_sign_editor.html에서 이미지로 바꾼다)
import os, io, importlib.util
from PIL import Image, ImageDraw
H_ = os.path.dirname(os.path.abspath(__file__)); _s = importlib.util.spec_from_file_location('xp_btex', os.path.join(H_, '../make_xipark/btex.py')); q0 = importlib.util.module_from_spec(_s); _s.loader.exec_module(q0); b = q0.b
G, W, noise, blocks, hx = b.G, b.W, b.noise, b.blocks, b.hx
b.SIGNS = {
 'comm': (900, 90, None, [G('COMMUNITY CENTER', '#e4e6e8', .96, .84, 'g7', sh='#6f6a64')], []),
 'twosome': (900, 90, '#2b2f38', [G('A TWOSOME PLACE', '#f2f1ee', .62, .5, 'g7', cx=.4)], [('r', '#c8372c', 0, 0, 1, .07)]), 'hansem': (620, 80, None, [G('한샘리하우스', '#d6362e', .6, .8, cx=.6, sh='#f0e8dc')], [('r', '#2f6fd0', .04, .2, .1, .8), ('r', '#d6362e', .12, .2, .18, .8), ('r', '#f0b428', .2, .2, .26, .8)]),
 'hiriver': (700, 80, None, [G('하이리버', '#8a7a2c', .4, .84, cx=.23, sh='#efe6cc'), G('부동산', '#c23a2e', .26, .76, cx=.6, sh='#f0e4dc'), G('2253-5500', '#7a6a3a', .24, .42, cx=.87)], []), 'bresh': (640, 90, '#2a2824', [G('BRESH FACTORY', '#dfc14c', .72, .5, 'g7', cx=.56), G('B', '#e6a63a', .1, .7, 'g9', cx=.09)], []),
 'animal': (640, 110, None, [G('동 물 병 원', '#f4f5f5', .92, .8, sh='#3a3f42')], []), 'massage': (640, 160, None, [G('경락·산전', '#f1f1ee', .56, .42, cx=.66, cy=.28, sh='#333333'), G('피부·산후', '#f1f1ee', .56, .42, cx=.66, cy=.74, sh='#333333'), G('예약 2233-1439', '#e6e6e0', .32, .22, cx=.18)], []),
 'hair': (600, 90, None, [G('리안헤어', '#f0efe9', .5, .8, cx=.3, sh='#44474a'), G('HAIR', '#e4e2da', .26, .5, 'mo6', cx=.8)], []), 'dental': (640, 90, None, [G('올치과의원', '#4fb3c9', .74, .84, cx=.52, sh='#23383f')], []), 'samsung': (700, 90, None, [G('삼성공인중개사', '#2f56b4', .66, .8, cx=.36, sh='#e8ecf4'), G('2234-1212', '#2f56b4', .24, .42, cx=.86) if False else G('부동산', '#d8352b', .2, .6, cx=.86, sh='#f2e6e2')], []),
 'ok': (560, 90, None, [G('OK부동산', '#c23a2e', .8, .84, sh='#f0e4dc')], []), 'miso': (560, 90, None, [G('미소공인중개사', '#c9a13a', .9, .74, sh='#4a4030')], []), 'cu': (700, 90, '#8bc53f', [G('CU', '#5b2d86', .16, .74, cx=.3), G('편의점', W, .16, .44, cx=.12)], []),
 'clinic': (560, 90, None, [G('한의원', '#e8e6de', .5, .84, sh='#3d4042')], []), 'academy': (560, 90, None, [G('수학 · 영어학원', '#e9b43a', .9, .72, sh='#4a4030')], []), 'yoga': (560, 90, None, [G('필라테스', '#d9a0b4', .6, .8, sh='#40383c')], []),
 'park': (640, 110, None, [G('금동어린이공원', '#f6f3e6', .92, .8, 'g7', sh='#3f4a34')], []),
 'inout': (760, 90, None, [G('OUT', '#e8e8e4', .1, .5, 'mo6', cx=.18), G('P', '#e8e8e4', .05, .66, 'mo6', cx=.5), G('IN', '#e8e8e4', .07, .5, 'mo6', cx=.76), G('제한높이 2.3m', '#e8e8e4', .14, .24, cx=.89)], []), 'height': (700, 60, '#f3f3ee', [G('차고높이제한 2.3M', '#c8372c', .8, .74)], [])}
b.SIGN2 = {}; b.FIXED = {'inout', 'height', 'park'}; SHOPC = b.SHOPC; sname = b.sname
def textures():
    o, cell = q0.textures(); T = {}; f = lambda c: Image.new('RGB', (256, 256), hx(c)); import random; R = random.Random(4)
    T['ltile'] = noise(blocks(512, 512, 8, 4, '#a8a199', ['#cbc3ba', '#c4bbb1', '#d0c8c0', '#c0b7ad'], 5, 1.2, 0), 4, 8), [4.8, 4.8]
    q = blocks(512, 512, 10, 9, '#4a4c50', ['#5e6165', '#595c60', '#63666a', '#55585c', '#6b6e72'], 6, .8, 0); d = ImageDraw.Draw(q)      # 어두운 돌 + 노란·흰 조각
    for i, (x, y) in enumerate([(60, 70), (300, 40), (210, 200), (420, 150), (90, 330), (360, 300), (250, 430), (450, 410), (30, 460)]): d.rectangle((x, y, x + 22, y + 22), fill=hx(['#d9c264', '#cfc9b4', '#8e9296'][i % 3]))
    T['cbase'] = noise(q, 5, 5), [8, 8]; q = f('#8fa5a3'); d = ImageDraw.Draw(q); [d.line((x, 0, x, 256), fill=hx('#6e8482'), width=3) for x in range(0, 256, 64)]
    for _ in range(26): x = R.randint(0, 250); d.line((x, 0, x + R.randint(-3, 3), R.randint(60, 250)), fill=hx(R.choice(['#7f9795', '#9fb3b0', '#84a08f'])), width=R.randint(2, 7))
    T['patina'] = noise(q, 6, 6), [4.8, 1.1]; q = f('#2f3233'); d = ImageDraw.Draw(q); [d.rectangle((0, y, 256, y + 13), fill=hx('#7d7f80')) for y in range(4, 256, 26)]; T['fin'] = noise(q, 3, 7), [1.2, 1.4]
    q = Image.new('RGB', (512, 256), hx('#33413f')); d = ImageDraw.Draw(q)
    for i in range(4):
        x = i * 128; c = hx(['#5f8d97', '#6d9aa2', '#557f8b', '#648f97'][i]); d.rectangle((x + 5, 5, x + 123, 70), fill=tuple(v + 10 for v in c)); d.rectangle((x + 5, 78, x + 123, 250), fill=c); d.polygon([(x + 5, 78), (x + 80, 78), (x + 5, 220)], fill=tuple(v + 16 for v in c))
        if i % 2: d.rectangle((x + 5, 150, x + 123, 156), fill=hx('#33413f'))
    T['cglass'] = noise(q, 3, 9), [4.8, 3.0]
    q = f('#2b2c2e'); d = ImageDraw.Draw(q); [d.rectangle((0, y, 256, y + 5), fill=hx('#55575a')) for y in range(3, 256, 14)]; [d.rectangle((x, 0, x + 6, 256), fill=hx('#1d1e20')) for x in (0, 125)]; T['louver2'] = noise(q, 3, 10), [2.4, 1.6]
    q = f('#8f4a34'); d = ImageDraw.Draw(q); [d.rectangle((0, y, 256, y + 7), fill=hx('#5d2f22')) for y in range(5, 256, 22)]; T['olouver'] = noise(q, 5, 11), [2.4, 2.0]; T['orange'] = noise(blocks(256, 256, 6, 4, '#8a4a36', ['#b9674a', '#b06045', '#c06e50'], 5, 1.2, 0), 4, 12), [2.4, 2.4]
    q = blocks(512, 512, 8, 5, '#77746f', ['#9b9791', '#94908a', '#a29e97'], 4, 1, 0); T['ptile'] = noise(q, 5, 13), [5.6, 4.8]      # 동 아래 화강석(쑥빛 회색)
    q = Image.new('RGB', (512, 512), hx('#b7b1a8')); d = ImageDraw.Draw(q)                                     # 꺾인 주차장 벽: 좁은 돌을 어긋 붙인 판
    for i in range(16):
        y = R.randint(-60, 0)
        while y < 512: h = R.randint(50, 120); d.rectangle((i * 32 + 1, y + 1, i * 32 + 30, y + h - 2), fill=hx(R.choice(['#c9c3ba', '#bfb9b0', '#d2ccc4', '#a9a49d']))); y += h
    T['slim'] = noise(q, 4, 14), [4.8, 4.8]; q = blocks(512, 512, 12, 5, '#6d6b6c', ['#8d8b8c', '#878586'], 3, .6, 0); d = ImageDraw.Draw(q)
    for _ in range(14): x, y = R.randint(0, 11) * 42, R.randint(0, 11) * 42; d.rectangle((x, y, x + 26, y + 40), fill=hx('#bdb8b2'))
    q = Image.new('RGB', (512, 512), hx('#8b857a')); d = ImageDraw.Draw(q)                                     # 암벽
    for _ in range(420):
        x, y, r_ = R.randint(0, 511), R.randint(0, 511), R.randint(14, 60); P = [(x + R.uniform(-1, 1) * r_, y + R.uniform(-.7, .7) * r_) for _ in range(4)]
        for ox in (-512, 0, 512):
            for oy in (-512, 0, 512): d.polygon([(a + ox, c + oy) for a, c in P], fill=hx(['#7d776c', '#968f83', '#a19a8c', '#6f6a60', '#8f8a7c', '#7a7a62'][_ % 6]))
    T['rock'] = noise(noise(q, 12, 21), 10, 22, 3), [9, 9]
    T['dark'] = f('#1b1c1e'), [4, 4]; T['fleck'] = noise(q, 4, 15), [6, 6]; q = f('#3f9cc0'); d = ImageDraw.Draw(q); [d.ellipse((x - 26, y - 20, x + 26, y + 20), fill=hx(c)) for x, y, c in ((50, 60, '#7cc4d8'), (180, 150, '#c9bfa8'), (90, 200, '#7cc4d8'))]; T['rubberb'] = noise(q, 6, 16), [9, 9]
    T['opave'] = noise(blocks(512, 512, 12, 6, '#a0694c', ['#c48a66', '#bb8160', '#cd9470', '#b27a5a'], 6, 1.5), 5, 17), [6, 6]; T['sand'] = noise(f('#cdb48a'), 14, 18, 4), [4, 4]; T['granite'] = noise(blocks(512, 512, 10, 5, '#9b9892', ['#c6c3bc', '#bdb9b2', '#cecbc4'], 4, 1), 4, 19), [5, 5]
    for k, (im, s) in T.items(): u = io.BytesIO(); im.save(u, 'WEBP', quality=86, method=4, exact=True); o[k] = (u.getvalue(), s)
    return o, cell

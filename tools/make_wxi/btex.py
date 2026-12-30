# 무늬와 간판 글자(왕십리자이). 텐즈힐·풍림 btex.py에 줄무늬 화강석 외벽, 갈색 블록 옹벽, 벌집 울타리, 유리 방음벽 등을 더한다. 상표 도안은 넣지 않고 글자만 쓴다
import os, io, random, importlib.util
H_ = os.path.dirname(os.path.abspath(__file__)); _s = importlib.util.spec_from_file_location('pn_btex', os.path.join(H_, '../make_pungnim/btex.py')); pn = importlib.util.module_from_spec(_s); _s.loader.exec_module(pn)
th, b, N, W, noise, blocks, hx, Image, ImageDraw = pn.th, pn.b, pn.N, pn.W, pn.noise, pn.blocks, pn.hx, pn.Image, pn.ImageDraw
K = '#1b1c1f'; DG = '#33363b'; T_ = lambda t, c='#e4e6e7', w=.86, f='g9', **k: N(t, c, w, f, **k)
keep = {k: b.SIGNS[k] for k in ('height', 'recyc') if k in b.SIGNS}

b.SIGNS = {**keep,
 'xi1': (900, 190, None, [T_('왕십리자이', '#e9ebec', sh='#2a2c30')], []), 'xi2': (900, 190, None, [T_('왕십리자이', '#e9ebec', sh='#2a2c30')], []), 'xi3': (760, 150, None, [T_('왕십리자이', '#e3e7ea', .9)], []), 'xi4': (760, 130, DG, [T_('왕십리자이', '#dfe3e6', .52)], []),
 'dae': (640, 120, None, [T_('대기만성', '#eceae4', .62, 'g9')], []), 'pila': (900, 110, None, [T_('이레인 필라테스 - 개인&그룹', '#e6e7e8', .94, 'g7')], []), 'salon': (620, 120, None, [N('살롱드', '#e2e5e8', .46, 'g8', cx=.27), N('HAIR', '#e2e5e8', .36, 'g7', cx=.76)], []),
 'realty': (760, 120, None, [N('자이', '#f2c42e', .22, 'g9', cx=.13), N('단지내', '#ee7a2c', .3, 'g9', cx=.4), N('부동산', '#f2c42e', .34, 'g9', cx=.76)], []), 'realv': (120, 520, '#f2c42e', [N(t, K, .62, 'g9', cy=.09 + .115 * i) for i, t in enumerate('자이단지내부동산')], []),
 'cu': (900, 110, '#7fc832', [N('편의점', W, .2, 'g9', cx=.16), N('CU', W, .11, 'g9', cx=.36)], [('r', '#5b3a9c', .27, .0, .45, 1)]), 'mg': (420, 90, '#1f56a8', [N('MG', W, .24, 'g9', cx=.2), N('365코너', W, .5, 'g8', cx=.64)], []),
 'pout': (900, 100, DG, [N('Out', '#d9dcde', .1, 'g7', cx=.18), N('Parking', '#d9dcde', .2, 'g7', cx=.5), N('In', '#d9dcde', .05, 'g7', cx=.82)], []), 'l101': (420, 90, None, [N('2   101   1', '#cfd3d6', .7, 'g7')], []), 'l104': (420, 90, None, [N('2   104   1', '#cfd3d6', .7, 'g7')], []),
 'kid': (760, 120, None, [N('구립 왕십리자이어린이집', '#f0d9a0', .92, 'g8', sh='#22242a')], []), 'comm': (760, 110, None, [N('주민공동시설', '#e6e8ea', .74, 'g8', sh='#2c2f34')], []),
 'ppole': (110, 330, K, [N('P', W, .5, 'g7', cy=.17), N('101~107', '#b9bec2', .74, 'g7', cy=.36)], []), 'drv': (260, 420, '#26348c', [N('운전자 주의사항', '#f2e04a', .84, 'g8', cy=.08), N('10', K, .16, 'g9', cx=.28, cy=.3), N('절대 서행', K, .4, 'g8', cy=.62), N('보행자 우선', K, .44, 'g8', cy=.78)], [('r', '#f2f3f4', .06, .16, .94, .92), ('b', '#f2f3f4', .14, .2, .42, .4, .5, .05, '#d8322c')]),
 'park': (420, 260, '#5a3a2c', [N('배롱소공원', '#f1e9dc', .78, 'g8', cy=.42), N('성동구', '#d9c6ae', .26, 'g7', cy=.76)], []), 'nosmk': (640, 130, '#f4e13a', [N('흡연금지', '#d2322c', .5, 'g9', cx=.56)], []),
 'blank1': (600, 120, None, [], []), 'blank2': (600, 120, None, [], []), 'blank3': (420, 160, None, [], [])}
b.SIGN2 = {}; b.FIXED = {'height', 'recyc', 'pout', 'l101', 'l104', 'drv'}; SHOPC = b.SHOPC
NAME = {'xi1': '상가 위 왕십리자이', 'xi2': '난계로 모서리 왕십리자이', 'xi3': '주차장 앞 이름돌', 'xi4': '주차장 입구 이름', 'dae': '대기만성', 'pila': '이레인 필라테스', 'salon': '살롱드 HAIR', 'realty': '자이단지내부동산', 'realv': '부동산 세로 간판', 'cu': '편의점 CU', 'mg': 'MG 365코너', 'kid': '구립 왕십리자이어린이집', 'comm': '주민공동시설', 'ppole': '주차장 기둥 안내', 'park': '배롱소공원 안내판', 'nosmk': '흡연금지 현수막', 'blank1': '빈 자리(104동 입구 위)', 'blank2': '빈 자리(상가 북쪽 끝)', 'blank3': '빈 자리(상가 기둥)'}; sname = lambda k: NAME.get(k) or b.sname(k)
def xiwall(w=1024, h=512, s=3):                         # 화강석 외벽: 밝고 어두운 세로 띠, 밝은 띠에 흰 가로줄. 12m x 6m
    im = Image.new('RGB', (w, h), hx('#94938f')); d = ImageDraw.Draw(im); X_ = [(0, 190, '#9a9994'), (190, 320, '#6d6c6e'), (320, 520, '#989792'), (520, 640, '#737274'), (640, 850, '#9d9c97'), (850, 1024, '#6a696c')]
    for a, e, c in X_:
        d.rectangle((a, 0, e, h), fill=hx(c))
        if c > '#8': [d.rectangle((a, y, e, y + 9), fill=hx('#c9c8c3')) for y in ((110, 366) if a % 3 else (238, 494))]
    im = noise(noise(im, 9, s), 6, s + 1, 3); d = ImageDraw.Draw(im); [d.line((0, y, w, y), fill=hx('#5f5e60'), width=1) for y in range(0, h, 64)]; return im
def hfence(w=512, h=384):                               # 벌집 무늬 짙은 회색 울타리(2m)
    im = Image.new('RGBA', (w, h), (74, 76, 84, 0)); d = ImageDraw.Draw(im); c = (76, 78, 86, 255); q = random.Random(4); d.rectangle((0, 0, 30, h), fill=c); d.rectangle((30, 16, w, 28), fill=c); d.rectangle((30, h - 34, w, h - 22), fill=c); r = 24
    for j in range(8):
        for i in range(11):
            x = 52 + i * 44 + (22 if j % 2 else 0); y = 46 + j * 42
            if x > w + 10: continue
            P = [(x + q.uniform(-4, 4) + r * a, y + q.uniform(-4, 4) + r * e) for a, e in ((0, -1.05), (.92, -.5), (.92, .5), (0, 1.05), (-.92, .5), (-.92, -.5))]; d.line(P + P[:1], fill=c, width=6)
    d.rectangle((0, h - 22, w, h), fill=(0, 0, 0, 0)); d.rectangle((0, 0, 30, h), fill=c); return im
def nglass(w=512, h=512):                               # 유리 방음벽(폭 3m, 높이 3m)
    im = Image.new('RGBA', (w, h), (150, 182, 178, 74)); d = ImageDraw.Draw(im); d.polygon([(60, 0), (230, 0), (90, h), (0, h), (0, 160)], fill=(208, 226, 224, 74)); d.rectangle((0, 0, 22, h), fill=(168, 188, 190, 255)); [d.rectangle((0, y, w, y + 6), fill=(196, 212, 212, 210)) for y in (0, 190, h - 8)]; [d.ellipse((4, y, 34, y + 26), fill=(226, 232, 232, 255)) for y in (30, 176, 330, 470)]; return im
def pkwin(w=512, h=256):                                # 주차장 창(짙은 유리 4x2)
    im = Image.new('RGB', (w, h), hx('#17191a')); d = ImageDraw.Draw(im); [d.rectangle((a, e, a + 116, e + 108), fill=hx(c)) for a, e, c in ((10, 12, '#26302f'), (134, 12, '#2f3b3a'), (262, 12, '#222a2a'), (386, 12, '#33403f'), (10, 134, '#1f2626'), (134, 134, '#262e2e'), (262, 134, '#2b3535'), (386, 134, '#1e2424'))]; d.rectangle((0, 0, w - 1, h - 1), outline=hx('#4b443c'), width=9); return im
def pilo(w=768, h=384):                                 # 필로티: 어두운 안쪽과 화강석 기둥
    im = Image.new('RGB', (w, h), hx('#1d1f22')); d = ImageDraw.Draw(im); q = random.Random(2); d.rectangle((0, h - 60, w, h), fill=hx('#4d4944'))
    for i in range(3): x = 60 + i * 256; d.rectangle((x + 60, 70, x + 150, h - 60), fill=hx('#2c3436')); d.rectangle((x + 66, 78, x + 104, h - 66), fill=hx('#3b484a')); d.rectangle((x - 26, 0, x + 26, h), fill=hx('#8d8b86')); d.rectangle((x + 14, 0, x + 26, h), fill=hx('#6d6b67'))
    return noise(im, 6, 3)
def front(kind, w=768, h=512):
    q = random.Random(kind); im = Image.new('RGB', (w, h), hx('#2a2c2f')); d = ImageDraw.Draw(im)
    if kind == 'dae':
        for i in range(9): x = i * w / 9; d.rectangle((x + 5, 40, x + w / 9 - 5, h - 14), fill=hx('#3a3432')); d.rectangle((x + 14, 60, x + w / 9 - 14, h - 130), fill=hx('#6c5a48')); [d.line((x + 14, y, x + w / 9 - 14, y), fill=hx('#2b2624'), width=4) for y in range(90, h - 130, 44)]
        d.rectangle((0, 0, w, 40), fill=hx('#1d1e20'))
    if kind == 'pila':
        for i in range(5): x = i * w / 5; d.rectangle((x + 6, 14, x + w / 5 - 6, 130), fill=hx('#4e5a5e')); d.rectangle((x + 6, 142, x + w / 5 - 6, h - 12), fill=hx('#c3cdd0')); d.polygon([(x + 20, 142), (x + 80, 142), (x + 30, h - 12), (x + 6, h - 12), (x + 6, 220)], fill=hx('#d7dfe1'))
    if kind == 'salon':
        d.rectangle((14, 14, w - 14, h - 14), fill=hx('#5c5f55')); d.rectangle((300, 40, 520, h - 14), fill=hx('#a59f86')); [d.ellipse((330 + i * 70, 60, 350 + i * 70, 90), fill=hx('#fff3c8')) for i in range(3)]; [d.rectangle((x, 0, x + 14, h), fill=hx('#26282b')) for x in (0, 140, 286, 520, 640, w - 14)]; d.rectangle((560, 210, 630, h - 14), fill=hx('#c9a13a'))
    if kind == 'realty':
        d.rectangle((0, 0, w, h), fill=hx('#f2c42e')); d.rectangle((26, 30, w - 26, h), fill=hx('#39434a')); d.rectangle((26, 30, w - 26, 120), fill=hx('#55626a')); [d.rectangle((44 + (i % 4) * 92, 150 + (i // 4) * 96, 126 + (i % 4) * 92, 234 + (i // 4) * 96), fill=hx(q.choice(['#f3f4f2', '#dfe8f2', '#f7ecd0']))) for i in range(12)]; d.rectangle((520, 120, 700, h), fill=hx('#2a3136')); d.rectangle((536, 136, 684, h - 10), fill=hx('#65757c'))
    if kind == 'cu':
        d.rectangle((0, 0, w, h), fill=hx('#dfe6e6'))
        for r in range(5):
            for i in range(34): d.rectangle((14 + i * 22, 70 + r * 84, 30 + i * 22, 126 + r * 84), fill=hx(q.choice(['#d8433a', '#f0c02e', '#3f8f57', '#2f66b0', '#f2f2ee', '#e58a34', '#7a4aa0'])))
            d.rectangle((0, 128 + r * 84, w, 138 + r * 84), fill=hx('#9aa2a4'))
        [d.rectangle((x, 0, x + 12, h), fill=hx('#3a3d41')) for x in (0, 190, 380, 570, w - 12)]; d.rectangle((0, 0, w, 40), fill=hx('#5b3a9c')); d.rectangle((0, 40, w, 52), fill=hx('#7fc832'))
    if kind == 'lob': d.rectangle((40, 60, w - 40, h), fill=hx('#3b474b')); [d.rectangle((x, 60, x + 10, h), fill=hx('#1a1c1e')) for x in (40, 240, 380, 520, w - 50)]; d.rectangle((250, 80, 380, h), fill=hx('#58686d'))
    if kind == 'atm': d.rectangle((0, 0, w, h), fill=hx('#1f56a8')); d.rounded_rectangle((60, 40, w - 60, h), 50, fill=hx('#e8edf0')); d.rectangle((110, 80, w - 110, h - 20), fill=hx('#2c4a4a')); d.rectangle((w // 2 - 6, 80, w // 2 + 6, h - 20), fill=hx('#c3ccd0'))
    if kind == 'comm':
        d.rectangle((0, 0, w, h), fill=hx('#5f7274')); [d.rectangle((x + 4, y + 4, x + 124, y + 124), fill=hx(q.choice(['#7f9a9a', '#6f8b8c', '#8fa9a6', '#5d7778']))) for x in range(0, w, 128) for y in range(0, h, 128)]; d.rectangle((0, 250, w, 268), fill=hx('#3b4144'))
    return noise(im, 5, 4)
def textures():
    o, cell = pn.textures(); T = {}; f = lambda c: Image.new('RGB', (256, 256), hx(c)); no = noise
    T['xiwall'] = xiwall(), [12, 6]; T['gst'] = no(no(blocks(512, 512, 4, 4, '#77777a', ['#8b8b8d', '#868689', '#909092'], 3, 0, 0), 9, 3), 5, 4, 3), [5, 4]; T['dgst'] = no(no(blocks(512, 512, 4, 5, '#3c3a3e', ['#5c595d', '#575458', '#615e62'], 5, 0, 0), 12, 3), 5, 9, 3), [4.4, 4]
    q = no(no(blocks(512, 512, 7, 12, '#4b362c', ['#7a5a48', '#8a6a55', '#6a4d3e', '#95765e', '#5f463a'], 5, .5, 0), 9, 3), 7, 4, 5); T['brickw'] = q, [3.4, 2.6]
    T['band'] = no(no(blocks(512, 128, 8, 1, '#59575a', ['#6a686b', '#a19f9d', '#706e71', '#69676a', '#aaa8a5', '#6d6b6e'], 6, 0, 0), 8, 3), 5, 4, 3), [8, 2]
    T['hfence'] = hfence(), [2, 1.5]; T['signgls'] = nglass(), [3, 3]; T['pkwin'] = pkwin(), [1, 1]; T['pilo'] = pilo(), [9, 3]
    for k in ('dae', 'pila', 'salon', 'realty', 'cu', 'lob', 'atm', 'comm'): T['f_' + k] = front(k), [1, 1]
    T['red'] = no(no(f('#7d3a37'), 7, 5), 5, 6, 4), [6, 6]; q = f('#c9a77c'); d = ImageDraw.Draw(q); d.ellipse((10, 20, 170, 150), fill=hx('#7fa7c4')); d.ellipse((120, 120, 260, 260), fill=hx('#a9553c')); T['rubbert'] = no(q, 7, 41), [9, 9]
    for k, (im, s) in T.items(): u = io.BytesIO(); im.save(u, 'WEBP', quality=84, method=4, exact=True); o[k] = (u.getvalue(), s)
    return o, cell
MASKS = tuple(pn.MASKS) + ('hfence',)

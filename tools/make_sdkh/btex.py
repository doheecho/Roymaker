# 무늬와 간판. 색·상호는 카카오 로드뷰(2025.07·2026.06·07)대로, 글자는 비슷한 공개 글꼴. 전화번호·상표 그림은 넣지 않는다 — sdkh_sign_editor.html에서 이미지로 바꾼다
import os, io, sys, random, importlib.util
import numpy as np
from PIL import Image, ImageDraw
H_ = os.path.dirname(os.path.abspath(__file__)); _s = importlib.util.spec_from_file_location('ep_btex', os.path.join(H_, '../make_epyeon/btex.py')); T5 = importlib.util.module_from_spec(_s); _s.loader.exec_module(T5); T3 = T5.T3
b, N, TT, noise, blocks, hx, W, slats, vt = T3.b, T3.N, T3.TT, T3.noise, T3.blocks, T3.hx, T3.W, T3.slats, T3.vt
STL = '#eceff1'
b.SIGNS = {
 # 상가 벽돌 띠(동 → 서)
 'gam': (1000, 120, None, [N('감각상자', '#6fc0a8', .4, 'jua', cx=.24, sh='#1c2a26'), N('아동발달센터', STL, .5, 'g9', cx=.72, sh='#2a2624')], []), 'slp': (420, 160, None, [N('SLP', '#e9e4f0', .56, 'mo6', cx=.62, sh='#4a2350')], [('e', '#8a3a6a', .17, .5, .34)]),
 'slp2': (1000, 130, None, [N('성동', '#f2f2f0', .16, 'g9', cx=.12, sh='#2a2624'), N('SLP', '#f29a3c', .2, 'mo6', cx=.34, sh='#2a2624'), N('영어학당', '#f6d04a', .44, 'g9', cx=.72, sh='#2a2624')], []), 'eng': (900, 130, None, [N('성동영어학당', '#8fd0a0', .94, 'g9', sh='#1d2c22')], []),
 'yudam': (1000, 120, None, [N('유담한의원', '#f4c94a', .6, 'g9', cx=.34, sh='#33261a'), N('2F', '#f4f4f2', .12, 'g9', cx=.82, sh='#33261a')], []), 'on365b': (900, 120, None, [N('365온가정의원', '#f2f4f5', .94, 'g9', sh='#33261a')], []),
 'pt': (900, 150, None, [N('헬스 PT 재활', '#f2e23a', .94, 'g9', sh='#33301a')], []), 'bwork': (900, 140, None, [N('BODYWORKS', '#8be3bd', .96, 'mo6', sh='#122a22')], []), 'sd24': (620, 170, None, [N('24시', '#e8484a', .44, 'g9', cx=.25, sh='#2a1616'), N('SD', '#f6f7f8', .36, 'mo6', cx=.76, sh='#2a2624')], []),
 'sdm': (1400, 120, None, [N('동물의료센터', '#f2f4f5', .46, 'g9', cx=.25, sh='#33261a'), N('동물영상센터', '#f2f4f5', .46, 'g9', cx=.75, sh='#33261a')], []), 'talk': (900, 150, None, [N('똑똑', '#f2c93a', .28, 'jua', cx=.16, sh='#33261a'), N('언어발달센터', '#e9f0f4', .6, 'g8', cx=.66, sh='#33261a')], []),
 'hana': (900, 170, None, [N('신당파인힐 하나·유보라', '#f2f4f5', .96, 'g9', sh='#23272a')], []),
 # 상가 2층 창
 'sdwin': (1900, 170, '#1d2a6e', [N('SD', '#f4f6fa', .07, 'mo6', cx=.07), N('동물영상센터', '#f4f6fa', .3, 'g9', cx=.28), N('- MRI·CT -', '#f2e04a', .24, 'g9', cx=.57), N('재활센터', '#f4f6fa', .2, 'g9', cx=.84)], []),
 'on1': (1800, 190, '#2f8f97', [N('누구에게나 열려있는', '#f2e66a', .16, 'g8', cx=.1), N('내과 · 소아과 · 이비인후과', '#f1f8f8', .48, 'g9', cx=.49), N('야간진료', '#f1f8f8', .18, 'g9', cx=.88)], []), 'on2': (1300, 260, None, [N('365', '#f4f6f7', .2, 'mo6', cx=.14), N('on', '#f4f6f7', .18, 'mo6', cx=.36), N('가정의원', '#eef1f3', .3, 'g8', cx=.66, cy=.56), N('진료중', '#e9e66a', .12, 'g8', cx=.92, cy=.3)], [('e', '#e8484a', .29, .2, .07)]),
 'md1': (700, 150, None, [N('동물메디컬센터', '#dfe4ee', .94, 'g9')], []), 'md2': (700, 400, None, [N('MRI·CT', '#e9c24a', .8, 'g9', cy=.25), N('영상센터', '#dfe4ee', .8, 'g9', cy=.75)], []), 'md3': (700, 150, None, [N('뇌 · 척추센터', '#dfe4ee', .94, 'g9')], []),
 # 상가 1층
 'sushi': (1000, 140, None, [N('상무초밥', '#f0ece2', .5, 'mjb', cx=.56, sh='#1b1a19')], [('e', '#b8342e', .2, .5, .2)]), 'sushib': (1300, 170, '#e9e3e6', [N('대한민국 초밥 1등 맛집', '#b8242e', .5, 'g9', cx=.34), N('상무초밥 왕십리점', '#3a3336', .3, 'g8', cx=.8)], []), 'bank': (900, 110, '#1f4fa8', [N('신한은행', '#f5f8fb', .34, 'g8', cx=.36), N('365 성동', '#cfe0f4', .16, 'g7', cx=.76)], [('e', '#f5f8fb', .1, .5, .3), ('e', '#1f4fa8', .1, .5, .18)]),
 'pharm': (760, 150, None, [N('곰돌이', '#f4f4f2', .44, 'g9', cx=.36, sh='#2a2624'), N('약국', '#e8484a', .3, 'g9', cx=.78, sh='#2a2624')], [('e', '#d8342e', .06, .5, .36)]), 'pharm2': (300, 420, '#f3f4f4', [N('약', '#d8283a', .6, 'g9', cy=.36), N('조제', '#d8283a', .5, 'g8', cy=.74)], []), 'udon': (900, 150, None, [N('도깨비 우동', '#e9f1f8', .94, 'g9', sh='#1f3a6a')], []),
 'gs25': (700, 190, None, [N('GS25', '#eaf2f6', .72, 'mo6', sh='#2a5a78')], [('r', '#4aa0c8', 0, .3, .1, .7), ('r', '#4aa0c8', .9, .3, 1, .7)]), 'gym': (300, 760, '#e9f0ec', [N('헬스장', '#2f8f74', .76, 'g9', cy=.2), N('입구', '#2f8f74', .5, 'g9', cy=.38)], [('e', '#2f8f74', .5, .66, .1)]), 'parkb': (1000, 90, '#e9d23a', [N('상가주차장', '#3a3424', .3, 'g9')], [('e', '#3a8f5a', .2, .5, .3), ('e', '#d8483c', .8, .5, .3)]),
 # 문주·동 벽
 'hgate': (1100, 130, None, [N('신당 파인힐 하나·유보라', '#4a5056', .96, 'g9', sh='#dfe3e6')], []), 'kgate': (1000, 150, None, [N('신당', '#4b4f55', .18, 'g9', cx=.1, sh='#e6e6e4'), N('KCC', '#3a4a72', .24, 'mo6', cx=.34, sh='#e6e6e4'), N('스위첸', '#4b4f55', .34, 'g9', cx=.7, sh='#e6e6e4')], []), 'switz': (900, 170, None, [N('SWITZEN', '#f4f6f7', .94, 'mo6', sh='#5a6066')], []), 'switz2': (900, 130, None, [N('SWITZEN', '#4b4f55', .9, 'mo6', sh='#dedfe0')], []),
 'addr': (560, 120, None, [N('난계로 130', '#5a5d60', .94, 'g8')], []), 'pk': (420, 150, None, [N('P', '#3a2a24', .3, 'mo6')], []), 'guard': (420, 110, '#3a3d40', [N('경비실', '#eceff0', .6, 'g8')], []),
 # 난계로변 건물
 'derm': (1100, 190, '#26356e', [N('한을남하늘', '#f4f5f8', .48, 'g9', cx=.28), N('피부과의원', '#f2d24a', .38, 'g9', cx=.76)], []), 'dermw': (900, 110, None, [N('한을남하늘 피부과', '#5a6a6c', .92, 'g9')], []), 'yuk': (1100, 170, '#2a1f1b', [N('전통육개장', '#f0e6d4', .26, 'mjb', cx=.17), N('육대장', '#f4d06a', .28, 'pen', cx=.48), N('보쌈한판 · 전골', '#f0e6d4', .28, 'mjb', cx=.82)], []),
 'oppa': (1100, 150, '#c8242c', [N('오빠화이팅!', '#ffe04a', .36, 'jua', cx=.24), N('체인사업본부', '#fff4ea', .44, 'g9', cx=.7)], []), 'print': (360, 260, '#e9b62a', [N('36524', '#c8242c', .84, 'mo6', cy=.3), N('PRINT', '#2a2624', .74, 'mo6', cy=.72)], []), 'naro': (1300, 210, '#e9eaeb', [N('NARO HAIR', '#26282a', .66, 'mo5', cx=.56)], [('b', '#8a8f92', .03, .18, .18, .82, .3, .06)]),
 'gop': (1100, 200, '#17171a', [N('우왕', '#f2f2f0', .26, 'g9', cx=.34), N('소곱창', '#f2f2f0', .36, 'g9', cx=.74)], [('r', '#d8342e', .5, .2, .55, .8)]), 'gopv': (200, 700, '#1c1c1f', [TT('소곱창', 'g9', W, .5, .5, .7, .7, v=1)], []), 'bhc': (900, 190, '#1f1d1a', [N('bhc', '#f2b92a', .3, 'mo6', cx=.26), N('치킨', '#f2b92a', .34, 'g9', cx=.66)], []), 'youth': (1000, 260, '#eef1f6', [N('서울 중구 리틀야구단 단원모집', '#23459a', .86, 'g9', cy=.34), N('누구나 함께해요', '#c8323c', .5, 'g8', cy=.72)], []),
 'dob': (620, 120, None, [N('디오비랩스', '#4a4d50', .9, 'g8')], []), 'banj': (1000, 150, '#f1cf2c', [N('품 목 스 티 커 제 작', '#2a2a28', .84, 'g9')], []), 'song': (620, 120, '#e4e6e8', [N('송원상사', '#2f4f8f', .8, 'g9')], []),
 'school': (700, 160, '#f0b21f', [N('어린이보호구역', '#23272a', .84, 'g9')], []),
}
b.SIGN2 = {}; b.FIXED = {'addr', 'pk', 'guard', 'parkb', 'school'}; SHOPC = b.SHOPC
NAME = {'gam': '감각상자 아동발달센터', 'slp': 'SLP', 'slp2': '성동SLP영어학당', 'eng': '성동영어학당', 'yudam': '유담한의원', 'on365b': '365온가정의원(벽돌 띠)', 'pt': '헬스 PT 재활', 'bwork': 'BODYWORKS', 'sd24': '24시 SD', 'sdm': '동물의료센터·동물영상센터', 'talk': '언어발달센터', 'hana': '신당파인힐 하나·유보라(상가)', 'sdwin': 'SD동물영상센터 창', 'on1': '365온 창 위', 'on2': '365on 가정의원', 'md1': '동물메디컬센터', 'md2': 'MRI·CT 영상센터', 'md3': '뇌·척추센터',
 'sushi': '상무초밥', 'sushib': '상무초밥 현수막', 'bank': '신한은행', 'pharm': '곰돌이약국', 'pharm2': '약국 창', 'udon': '도깨비 우동', 'gs25': 'GS25', 'gym': '헬스장 입구', 'hgate': '하나·유보라 문주', 'kgate': '신당 KCC 스위첸 문주', 'switz': 'SWITZEN 유리집', 'switz2': 'SWITZEN 102동 벽', 'derm': '한을남하늘피부과', 'dermw': '한을남하늘피부과 창', 'yuk': '육개장집', 'oppa': '오빠화이팅', 'print': '36524 PRINT', 'naro': 'NARO HAIR', 'gop': '우왕소곱창', 'gopv': '소곱창 세로', 'bhc': 'bhc치킨', 'youth': '리틀야구단 현수막', 'dob': '디오비랩스', 'banj': '노란 간판', 'song': '송원상사'}
sname = lambda k: NAME.get(k, k)
def textures():
    o, cell = T5.textures(); T = {}; q = random.Random(77); f = lambda c, w=256, h=256: Image.new('RGB', (w, h), hx(c)); lt = lambda c, v=16: tuple(min(255, int(a + v)) for a in (hx(c) if isinstance(c, str) else c))
    slab = lambda cs, n, m, mort, s, g=2, k=5, w=512, h=512: noise(noise(blocks(w, h, n, m, mort, cs, g, 0, 0), k, s), 3, s + 1, 5)
    def glass(w, h, fr, gl, nx, ny, t_=8, shine=18):
        im = f(fr, w, h); d = ImageDraw.Draw(im)
        for i in range(nx):
            for j in range(ny): x0, x1, y0, y1 = i * w / nx + t_ / 2, (i + 1) * w / nx - t_ / 2, j * h / ny + t_ / 2, (j + 1) * h / ny - t_ / 2; c = hx(q.choice(gl)); d.rectangle((x0, y0, x1, y1), fill=c); d.polygon([(x0, y0), (x0 + (x1 - x0) * .7, y0), (x0, y0 + (y1 - y0) * .8)], fill=lt(c, shine))
        return im
    # 땅
    T['redroad'] = noise(noise(f('#9a4a42'), 9, 101), 4, 102, 3), [7, 7]; T['kpave'] = noise(blocks(256, 256, 8, 4, '#77777c', ['#9b9aa0', '#8b8a91', '#a9a8ad', '#84838a'], 2), 4, 103), [3.2, 3.2]
    im = blocks(256, 256, 16, 8, '#8d8c90', ['#c9c8cc', '#c3c2c6', '#cfced2'], 1); d = ImageDraw.Draw(im); a = np.array(im); a[128:] = (a[128:] * .62).astype(np.uint8); T['kband'] = noise(Image.fromarray(a), 4, 104), [5, 5]
    T['rubberd'] = noise(f('#a5614a'), 7, 105), [9, 9]; T['rockw'] = noise(noise(blocks(512, 256, 2, 5, '#4d5244', ['#b4b3ae', '#a5a49f', '#c0bfba', '#979691'], 9, .6, 0), 15, 106), 9, 107, 5), [6.5, 1.5]
    # 하나·유보라
    T['hst'] = slab(['#b9bbbc', '#b2b4b5', '#bfc1c2', '#adafb0'], 5, 4, '#8f9192', 111), [7.2, 4.5]; T['hmet'] = slab(['#a3a8ab', '#9da2a5', '#a9aeb1'], 2, 4, '#7b8083', 112, 2, 2), [5.6, 2.4]
    T['pbrick'] = noise(blocks(512, 512, 26, 12, '#a7988c', ['#8f4434', '#a2533e', '#7c3a30', '#b0634a', '#6a3530', '#9a4a3a', '#5a3a38'], 2, 1), 7, 113), [2.9, 2.0]
    T['pglass'] = glass(1024, 384, '#2b2e31', ('#3c4a4e', '#46565a', '#35434a', '#536364', '#2f3b41'), 6, 2, 9), [9, 3.5]; T['pgl2'] = glass(1024, 512, '#33373a', ('#50646b', '#465a62', '#5d7279', '#3f5159'), 8, 3, 9), [12, 4.2]; T['pgl3'] = glass(1024, 384, '#3b4043', ('#7f979c', '#6f888e', '#90a6aa', '#627b81'), 10, 2, 8), [14, 3.4]
    im = f('#9ea2a5', 512, 256); d = ImageDraw.Draw(im)
    for i in range(16): d.rectangle((i * 32, 0, i * 32 + 30, 256), fill=hx(q.choice(['#aeb2b4', '#9a9ea1', '#868a8d', '#b8bbbd', '#a5a9ab'])))
    T['pscr'] = noise(im, 3, 114), [9.6, 3.6]; T['pdark'] = slab(['#4b4f53', '#505458', '#474b4f'], 1, 4, '#36393c', 115, 3, 2, 512, 128), [6, 1]; im = f('#1c1d1f'); d = ImageDraw.Draw(im); [d.rectangle((0, y, 256, y + 8), fill=hx('#323437')) for y in range(0, 256, 16)]; T['plouv'] = im, [1, 1.1]
    T['navy'] = glass(1024, 384, '#23262e', ('#27306a', '#2b3474', '#232b5e'), 8, 2, 7, 10), [12, 3.0]; T['teal'] = glass(1024, 384, '#2a3437', ('#2c4148', '#273a42', '#33505a'), 8, 2, 7, 12), [12, 3.0]
    T['grate'] = noise(slats('#55585b', '#7b7f82', 14, 116), 3, 116), [2, 1.4]
    # KCC
    im = f('#8d8e92', 1024, 512); d = ImageDraw.Draw(im); x = 0
    while x < 1024: w_ = q.choice([64, 96, 128, 48]); c = q.choice(['#a7a6a8', '#8b8b8f', '#99989b', '#7e7e83', '#b1b0b1']); d.rectangle((x, 0, x + w_ - 2, 512), fill=hx(c)); x += w_
    [d.rectangle((0, y, 1024, y + 2), fill=hx('#6d6d72')) for y in range(0, 512, 102)]; T['kst'] = noise(noise(im, 5, 121), 4, 122, 5), [12, 6]
    im = blocks(512, 256, 6, 3, '#4a281a', ['#8a4d2c', '#95552f', '#7e4527', '#a05d35'], 2); T['kwood'] = noise(im, 6, 123), [4.8, 2.4]; T['ktile'] = slab(['#a04a2c', '#ab5230', '#944327', '#b45c38'], 4, 5, '#6a2f1c', 124, 2, 6), [4.2, 1.7]
    T['kwht'] = slab(['#e7e6e3', '#e2e1de', '#ebeae7'], 3, 4, '#c6c5c2', 125, 2, 3), [7, 4.2]; T['tealg'] = glass(512, 256, '#33464a', ('#4fa7a8', '#5bb3b2', '#469a9d', '#67bcba'), 4, 1, 8), [4.4, 2.5]; T['kwin'] = glass(1024, 128, '#3d4043', ('#4f6166', '#5b6e73', '#45565b'), 8, 1, 8), [9, 1]; T['klou'] = noise(slats('#4b4d50', '#6c6e71', 10, 126), 2, 126), [2, .9]
    # 집
    br = lambda cs, m, s: noise(blocks(512, 512, 24, 10, m, cs, 2, 1), 7, s)
    T['hbr'] = br(['#8e4a3a', '#98523f', '#83412f', '#a05a46'], '#a89a8c', 131), [2.2, 1.7]; T['hbr2'] = br(['#6f3b31', '#7a4337', '#65342b', '#834c3e'], '#8c7f74', 132), [2.2, 1.7]; T['hbr3'] = br(['#b08a66', '#ba9470', '#a67f5c', '#c19c78'], '#8f8070', 133), [2.2, 1.7]
    T['btile'] = slab(['#c9bfb0', '#c2b8a9', '#d0c6b7', '#bdb3a4'], 8, 6, '#9a9184', 134), [4.8, 3.2]; T['gtil'] = slab(['#b7b8b6', '#b0b1af', '#bebfbd'], 6, 5, '#8e8f8d', 135), [5, 3]; T['wren'] = noise(noise(f('#d8d6cf'), 5, 136), 5, 137, 7), [6, 6]; T['gren'] = noise(noise(f('#a9aaa6'), 6, 138), 6, 139, 7), [6, 6]
    im = f('#9fa4a6', 256, 128); d = ImageDraw.Draw(im); [d.rectangle((x + 4, 0, x + 12, 128), fill=hx('#f1f3f3')) for x in range(0, 256, 16)]; T['wlouv'] = im, [2.4, 1.2]
    for nm, fr, gl in (('hwin', '#eceeed', ('#55696c', '#62777a', '#4a5d61')), ('hwind', '#3c3f41', ('#4d5f63', '#5b6e72', '#415257')), ('hwint', '#8a9a96', ('#4f8f88', '#5d9d95', '#45827c'))): T[nm] = glass(256, 192, fr, gl, 2, 1, 16), [1.8, 1.3]
    im = f('#6b7176', 192, 320); d = ImageDraw.Draw(im); d.rectangle((14, 14, 178, 306), fill=hx('#4a5055')); [d.rectangle((26, y, 166, y + 52), outline=hx('#7d858b'), width=4) for y in (30, 100, 170, 240)]; d.ellipse((150, 158, 164, 172), fill=hx('#c9b46a')); T['hdoor'] = im, [1, 1]
    im = f('#4c4844', 256, 256); d = ImageDraw.Draw(im)
    for j in range(8):
        for i in range(-1, 9): x = i * 32 + (j % 2) * 16; c = q.choice(['#6b615a', '#5f5650', '#766b62']); d.pieslice((x, j * 32 - 8, x + 32, j * 32 + 36), 0, 180, fill=hx(c)); d.rectangle((x, j * 32, x + 31, j * 32 + 14), fill=hx(c))
    T['htile'] = noise(im, 7, 141), [2, 2]; T['groof'] = noise(noise(f('#4f8a6c'), 8, 142), 7, 143, 6), [6, 6]; T['croof'] = noise(noise(f('#9c9b95'), 8, 144), 7, 145, 6), [6, 6]; T['broof'] = noise(slats('#2f62a0', '#4a7fc0', 12, 146), 4, 146), [3, 3]; T['shut'] = noise(slats('#8f9396', '#b4b8ba', 18, 147), 3, 147), [3, 2.6]
    im = Image.new('RGBA', (512, 128), (0, 0, 0, 0)); d = ImageDraw.Draw(im); [d.rectangle((0, y, 512, y + 7), fill=(206, 208, 206, 255)) for y in (4, 112)]; [d.rectangle((x, 4, x + 9, 128), fill=(226, 228, 226, 255)) for x in range(0, 512, 21)]; d.polygon([(0, 84), (128, 62), (256, 84), (384, 62), (512, 84), (512, 96), (384, 76), (256, 96), (128, 76), (0, 96)], fill=(96, 140, 104, 255)); T['lrail'] = im, [4.4, 1.15]
    im = Image.new('RGBA', (512, 128), (0, 0, 0, 0)); d = ImageDraw.Draw(im); [d.rectangle((0, y, 512, y + 6), fill=(70, 72, 74, 255)) for y in (4, 108)]; [d.rectangle((x, 4, x + 6, 128), fill=(74, 76, 78, 255)) for x in range(0, 512, 20)]; T['krail'] = im, [4, 1.1]
    for k, (im, s) in T.items(): u = io.BytesIO(); im.save(u, 'WEBP', quality=88, method=4, exact=True); o[k] = (u.getvalue(), s)
    return o, cell
MASKS = {*T5.MASKS, 'lrail', 'krail'}
if __name__ == '__main__':
    o, c = textures(); P = Image.new('RGB', (1700, 1250), (120, 124, 126)); x = y = 0
    for k in list(o)[-48:]:
        im = Image.open(io.BytesIO(o[k][0])).convert('RGBA'); im.thumbnail((200, 180)); P.paste(im, (x, y), im); ImageDraw.Draw(P).text((x + 2, y + 182), k, fill=(255, 255, 0)); x += 210
        if x > 1500: x = 0; y += 200
    P.save('/home/claude/work/tex.png'); pg = [k for k in o if k.startswith('shopsign')]; print(pg); Q = Image.new('RGB', (1024 * len(pg), 1024), (90, 94, 98))
    for i, k in enumerate(pg): im = Image.open(io.BytesIO(o[k][0])).convert('RGBA'); Q.paste(im, (1024 * i, 0), im)
    Q.save('/home/claude/work/signs.png')

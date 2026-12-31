# 무늬와 간판. 상호·색은 거리뷰(2025.10·2026.09)대로, 글자는 비슷한 공개 글꼴. 전화번호와 상표 그림은 넣지 않는다 — prugio_sign_editor.html에서 이미지로 바꾼다
import os, io, sys, random, importlib.util
import numpy as np
from PIL import Image, ImageDraw
H_ = os.path.dirname(os.path.abspath(__file__)); _s = importlib.util.spec_from_file_location('hd_btex', os.path.join(H_, '../make_haengdang/btex.py')); T3 = importlib.util.module_from_spec(_s); _s.loader.exec_module(T3); T2 = T3.T2
b, N, TT, noise, blocks, hx, W, slats, vt, wins, tx = T3.b, T3.N, T3.TT, T3.noise, T3.blocks, T3.hx, T3.W, T3.slats, T3.vt, T3.wins, T3.tx
b.SIGNS = {
 # 상가동(서→동)
 'cafein': (900, 190, '#f4f4f1', [N("CAFE'IN", '#1f2022', .56, 'mo6', cx=.33), N('24', '#1f2022', .15, 'mo6', cx=.8, cy=.42), N('신당점', '#5a5c5e', .1, 'g7', cx=.92, cy=.76)], [('e', '#d8442e', .685, .45, .3), ('e', '#f4f4f1', .705, .4, .24)]),
 'icecream': (900, 180, '#e8559a', [N('아이스크림', '#f6e7ee', .46, 'jua', cx=.42, cy=.46), N('할인점', '#ffe24a', .22, 'jua', cx=.82, cy=.44)], [('e', '#3a2f6a', .1, .46, .36), ('e', '#f3b3d0', .1, .46, .26), ('r', '#f2a93c', 0, .88, 1, 1)]), 'icev': (110, 560, '#f0a9c4', [TT('24시 무인 아이스크림', 'jua', '#4a2f6a', .5, .5, .62, .9, v=1)], []),
 'sol': (900, 210, '#1d1c1c', [N('Sola', '#8a5a3a', .13, 'mjb', cx=.16), N('쏠헤어', '#26231f', .16, 'g8', cx=.5)], [('r', '#c98a4a', .04, .16, .96, .84), ('r', '#efe9dd', .055, .22, .945, .78)]),
 'gamdo': (900, 170, '#8fa9d8', [N('부동산', '#f7f8fb', .28, 'mjb', cx=.34), N('감도°', '#22304a', .26, 'mjb', cx=.68)], []),
 'laundry': (900, 190, '#e4edf4', [N('하얀세탁소', '#3a7fc0', .62, 'pen', cx=.54)], [('e', '#8fc0e0', .13, .5, .28)]), 'laundv': (160, 260, '#f4d21f', [N('세', '#c8283a', .7, 'g9', cy=.3), N('탁', '#c8283a', .7, 'g9', cy=.72)], []),
 'special': (900, 180, '#2356a4', [N('특집', '#ffe04a', .24, 'g9', cx=.18), N('공인중개사', W, .56, 'g9', cx=.64)], []), 'tina': (900, 190, '#e14f8c', [N('티나헤어', '#fff3f7', .56, 'g9')], []), 'const': (900, 190, '#4a3f96', [N('건 설', '#e9e6f6', .4, 'g9')], []),
 'spv1': (200, 520, '#eceae6', [TT('부동산감도', 'mjb', '#3a3d42', .5, .5, .5, .86, v=1)], []), 'spv2': (200, 520, '#b8252e', [TT('티나헤어', 'g9', W, .5, .5, .6, .82, v=1)], []), 'spv3': (200, 520, '#f1ece6', [TT('공인중개사사무소', 'g9', '#c8323a', .5, .5, .5, .92, v=1)], []), 'sash': (760, 190, '#2f74c8', [N('대한 하이샤시', W, .68, 'g9', cx=.58)], [('e', '#f0c23a', .12, .5, .3), ('r', '#2f74c8', .12, .5, .2, .8)]), 'gv1': (200, 420, '#b8252e', [TT('행운부동산', 'g9', W, .5, .5, .56, .86, v=1)], []), 'icea': (180, 460, '#f3b8d2', [N('아이스', '#6a3a8a', .7, 'jua', cy=.42), N('크림', '#6a3a8a', .54, 'jua', cy=.58), N('할인점', '#c8325a', .6, 'jua', cy=.76)], [('e', '#8a5ab0', .5, .18, .14)]),
 # 단지
 'pru': (620, 110, None, [N('P R U G I O', '#b98a3c', .96, 'mo5', sh='#4a3a1c')], []), 'p2': (260, 90, '#26282b', [N('P - 2', '#c9b88a', .6, 'mo5')], []), 'fit1': (620, 120, None, [N('신당 푸르지오', '#b98a3c', .9, 'g8', sh='#3a2e18')], []), 'fit2': (620, 80, None, [N('Fitness Center', '#a87c34', .9, 'mo5', sh='#3a2e18')], []), 'ppole': (180, 520, '#3c4046', [N('P', '#e9edf0', .5, 'mo6', cy=.42), N('푸르지오', '#c9d0d4', .7, 'g7', cy=.1)], []), 'pgate': (420, 120, '#2c6f4a', [N('지하주차장 출입구', W, .86, 'g8')], []),
 'g1': (150, 150, None, [N('1', '#5a4a3a', .3, 'mo6')], []), 'g2': (150, 150, None, [N('2', '#5a4a3a', .42, 'mo6')], []), 'gname': (760, 150, '#8d8f92', [N('신당 푸르지오', '#f3efe2', .7, 'g8')], []), 'play': (420, 90, '#1f3f7a', [N('어린이 놀이터', '#f0e7a0', .8, 'jua')], []),
 # 동화동주민센터
 'dong': (1500, 190, None, [N('동화동주민센터', '#f2f3f3', .96, 'g9', sh='#4a4d52')], []), 'soop': (640, 220, None, [N('남산자락숲길', '#2f7f74', .94, 'g8', sh='#e3e0dd')], []), 'mono': (760, 220, None, [N('대현산배수지공원', '#2f7f74', .62, 'g8', cy=.2, sh='#e3e0dd'), N('모노레일', '#2f7f74', .56, 'g9', cy=.66, sh='#e3e0dd')], []), 'dongs': (620, 130, '#e9ebec', [N('동화동주민센터', '#3a4248', .7, 'g8', cx=.58)], [('e', '#c8323c', .13, .5, .26)]), 'kiosk': (520, 90, '#2f6a58', [N('무인민원발급 ZONE', '#f1f5f0', .86, 'g8')], []),
 'ban1': (1100, 200, '#bfe3de', [N('동화 숲 속 북카페', '#2a4a8a', .56, 'g9', cx=.4), N('오픈', '#e0632f', .16, 'g9', cx=.84)], []), 'ban2': (1100, 200, '#f1eef4', [N('어르신 교통비', '#6a2f8a', .4, 'g9', cx=.3), N('계속 지원합니다', '#2a4a8a', .42, 'g9', cx=.74)], []), 'ban3': (1100, 200, '#dfe9f4', [N('주민등록 사실조사', '#23509a', .74, 'g9')], [('r', '#f2a03c', 0, .9, 1, 1)]),
 # 예수소망교회·동화어린이공원
 'chg': (900, 170, None, [N('예수소망교회', '#c79a3c', .96, 'g8', sh='#4a3a1c')], []), 'chv': (150, 900, '#efe6ee', [TT('예수소망교회', 'mjb', '#5a3a7a', .5, .56, .6, .7, v=1)], [('r', '#c86a9a', .46, .06, .54, .16), ('r', '#c86a9a', .36, .09, .64, .115)]), 'chb': (560, 240, '#e9d86a', [N('게시판', '#3a3426', .34, 'g8', cx=.74), N('주일예배 안내', '#e9f0ea', .36, 'g8', cx=.22)], [('r', '#3f7a5c', 0, 0, .46, 1)]),
 'parkn': (900, 160, None, [N('동화어린이공원', '#2a2723', .94, 'g8', sh='#d9d6d0')], []), 'garden': (520, 200, '#7a5a3a', [N('동화의뜰', '#f3e9cf', .7, 'pen')], []),
 # 다산로36길 북쪽 상가
 'hstar': (420, 130, '#1f1e1e', [N('헤어스타', '#e7c98a', .74, 'mjb')], []), 'soon': (900, 150, '#e9e4ea', [N('계경순대국', '#4a3a6a', .56, 'g9')], []), 'meat': (900, 170, '#1f7a4c', [N('대성정육점', '#f3f5ee', .6, 'g9', cx=.58)], [('e', '#f3f5ee', .13, .5, .3), ('e', '#c8323c', .13, .5, .22)]), 's21': (900, 170, '#26241f', [N('21세기', '#f4c91f', .3, 'g9', cx=.2), N('공인중개사', '#f4c91f', .5, 'g9', cx=.68)], []),
 'bank': (900, 190, '#d8232c', [N('부동산', W, .36, 'g9', cx=.26), N('뱅크', '#f6d51f', .22, 'g9', cx=.6)], [('r', '#f2ede2', .76, .1, .98, .9)]), 'bankv': (170, 520, '#c8232c', [TT('부동산', 'g9', '#f6e06a', .5, .5, .66, .8, v=1)], []), 'gs': (620, 120, '#f1f4f6', [N('GS25', '#2458a8', .36, 'mo6')], [('r', '#2f8fc8', 0, .82, 1, 1), ('r', '#3fa06a', 0, 0, 1, .1)]),
 'hamir': (700, 110, None, [N('(주)하미르 코스메틱', '#2a2723', .96, 'g8', sh='#cfc8bc')], []), 'gold': (420, 120, None, [N('금 빛', '#6a4a24', .5, 'g9', sh='#cfc8bc')], []), 'jungd': (900, 230, '#e8e6e2', [N('정담', '#e0632f', .26, 'g9', cx=.28), N('데이케어센터', '#4a4c50', .52, 'g8', cx=.7)], [('e', '#f0a03c', .08, .5, .26)]), 'jungw': (900, 90, '#f0ece6', [N('주야간보호 · 방문요양', '#c8482e', .7, 'g8')], []), 'soccer': (900, 140, '#1f2022', [N('파시온축구클럽', '#eef0f0', .74, 'g9')], []),
 'itsme': (900, 190, '#eef0f2', [N("IT's Me", '#2a3550', .32, 'mo6', cx=.22), N('심리상담센터', '#2a3550', .44, 'g9', cx=.68)], []), 'sdhd': (620, 170, '#26241f', [N('신당현대부동산', '#f4c91f', .88, 'g9')], []), 'sdhdv': (150, 460, '#f3f1ee', [TT('현대공인중개사', 'g9', '#d8323c', .5, .5, .6, .92, v=1)], [])}
b.SIGN2 = {}; b.FIXED = {'mono', 'fit1', 'gold', 'fit2', 'gname', 'soop', 'parkn', 'dong', 'garden', 'g1', 'g2', 'p2', 'pgate', 'play', 'ban1', 'ban2', 'ban3', 'kiosk', 'ppole'}; SHOPC = b.SHOPC
NAME = {'cafein': "CAFE'IN 24", 'pru': '푸르지오 글자(주차장 입구)', 'dong': '동화동주민센터(둥근 벽)', 'dongs': '동화동주민센터(현관)', 'bank': '부동산뱅크', 's21': '21세기공인중개사', 'gs': 'GS25', 'itsme': "IT's Me 심리상담센터", 'chg': '예수소망교회(금색 글씨)', 'chv': '예수소망교회(세로 현수막)', 'spv1': '부동산감도(옹벽)', 'spv2': '티나헤어(옹벽)', 'spv3': '공인중개사(옹벽)', 'fit1': '신당 푸르지오(정문 벽)', 'gname': '신당 푸르지오(문패)', 'chb': '교회 게시판', 'icea': '아이스크림 입간판'}; sname = lambda k: NAME.get(k) or b.sname(k)
def textures():
    o, cell = T3.textures(); T = {}; q = random.Random(23); f = lambda c, w=256, h=256: Image.new('RGB', (w, h), hx(c))
    slab = lambda cs, n, m, mort, s, g=2, k=5: noise(noise(blocks(512, 512, n, m, mort, cs, g, 0, 0), k, s), 3, s + 1, 5)
    # 방음벽: 세로골 콘크리트 + 초록 유리. 가운데 칸에는 마름모 벽돌무늬
    im = Image.new('RGB', (1024, 512), hx('#57504a')); d = ImageDraw.Draw(im)
    for x in range(0, 1024, 16): d.rectangle((x, 190, x + 8, 512), fill=hx(q.choice(['#6d655d', '#746b62', '#665e56'])))
    for i in range(5):
        for s in (-1, 1): x = 768 + s * i * 22; d.rectangle((x - 15, 330 - (4 - i) * 26 + 40, x + 15, 330 - (4 - i) * 26 + 62), fill=hx('#3e3934')); d.rectangle((x - 15, 370 + (4 - i) * 22, x + 15, 370 + (4 - i) * 22 + 20), fill=hx('#3e3934'))
    for i in range(2): d.rectangle((i * 512, 0, i * 512 + 511, 190), fill=hx('#8a9a90')); d.rectangle((i * 512 + 14, 14, i * 512 + 498, 178), fill=hx(('#8fbfa0', '#9ac8a8')[i])); d.polygon([(i * 512 + 14, 14), (i * 512 + 300, 14), (i * 512 + 14, 150)], fill=hx('#a9d3b6')); d.rectangle((i * 512 - 14, 0, i * 512 + 14, 512), fill=hx('#4a4541'))
    T['swall'] = noise(im, 6, 31), [7.0, 3.5]
    im = Image.new('RGB', (512, 512), hx('#4b5a50')); d = ImageDraw.Draw(im); [d.rectangle((x + 26, y + 10, x + 236, y + 246), fill=hx(c)) for x, y, c in ((0, 0, '#5f8f74'), (256, 0, '#578568'), (0, 256, '#4f7a62'), (256, 256, '#588a6e'))]; [d.rectangle((x, 0, x + 22, 512), fill=hx('#8b8a84')) for x in (0, 256)]; T['gpanel'] = noise(im, 5, 32), [4.0, 2.6]
    im = Image.new('RGBA', (512, 256), (232, 234, 230, 0)); d = ImageDraw.Draw(im); w_ = (236, 238, 234, 255); [d.rectangle((0, y, 512, y + 12), fill=w_) for y in (16, 214)]; d.rectangle((0, 0, 24, 256), fill=w_)
    for x, y, r, a0, a1 in ((90, 220, 110, 200, 330), (210, 20, 120, 20, 160), (330, 210, 130, 190, 320), (430, 30, 110, 40, 170), (150, 120, 60, 0, 360), (380, 120, 56, 0, 360), (270, 130, 84, 90, 280)): d.arc((x - r, y - r, x + r, y + r), a0, a1, fill=w_, width=10)
    [d.line(L, fill=w_, width=9) for L in ([(40, 214), (120, 28)], [(200, 214), (270, 28)], [(320, 214), (300, 28)], [(470, 214), (440, 28)])]; T['wleaf'] = im, [2.6, 1.25]
    T['ctile'] = slab(['#b9aeb0', '#beb3b5', '#b4a9ab'], 8, 10, '#94898b', 33), [5.6, 4.0]; T['cstone'] = slab(['#c9bfae', '#d2c8b7', '#bfb5a4', '#cdbfa6', '#b9af9f'], 7, 5, '#a39a8b', 35, 2, 7), [6.4, 5.0]; T['zinc'] = noise(slats('#6f7478', '#8d9296', 9, 37).rotate(90, expand=True), 4, 37), [4.2, 4]
    im = noise(noise(f('#a9a69f', 512, 512), 6, 38), 7, 39, 6); d = ImageDraw.Draw(im); [d.line(L, fill=hx('#8b8882'), width=3) for L in ([(0, 0), (512, 0)], [(0, 256), (512, 256)], [(0, 0), (0, 512)], [(256, 0), (256, 512)])]; [d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=hx('#6d6a65')) for x in (48, 208, 304, 464) for y in (60, 196, 316, 452)]; T['expc'] = im, [3.6, 3.6]
    im = f('#6b5a44', 512, 512); d = ImageDraw.Draw(im)
    for j in range(9):
        for i in range(-1, 8): x, y = i * 73 + (j % 2) * 34 + q.randint(-6, 6), j * 57 + q.randint(-4, 4); d.polygon([(x + 5, y + q.randint(4, 14)), (x + 36, y + 3), (x + 68, y + q.randint(4, 14)), (x + 69, y + 40), (x + 40, y + 53), (x + 6, y + 44)], fill=hx(q.choice(['#b39a72', '#a88d64', '#c0a880', '#9c8462', '#b89f7a', '#8f7a5c'])))
    T['flag'] = noise(im, 8, 40), [3.4, 3.4]
    T['dblock'] = slab(['#a09c94', '#a8a49c', '#98948c'], 5, 10, '#4a4843', 41, 7), [4.0, 1.6]; T['mall'] = slab(['#b5b2ac', '#bcb9b3', '#aeaba5'], 2, 3, '#8f8c86', 42, 2, 7), [4.2, 2.4]; T['gold'] = slab(['#e8e2d4', '#eee8da', '#e3ddcf'], 8, 6, '#c9c2b2', 43), [5.4, 5.0]; T['dkst'] = slab(['#4b4a49', '#525150', '#454443'], 7, 5, '#373635', 44), [5, 4.4]; T['ypl'] = noise(f('#e9cf86'), 6, 45), [5, 5]
    G1 = ('#5f8a88', '#6b9694', '#557f7e', '#88a9a6'); T['w_grid'] = wins('#5b5f62', G1, q, 6, None, (.02, .98)), [1, 1]; T['w_cc'] = wins('#3a3d40', ('#7c9a92', '#88a69e', '#6f8d86'), q, 3, None, (.04, .96)), [1, 1]; T['garaged'] = noise(f('#1b1c1e'), 4, 46), [4, 4]
    im = Image.new('RGBA', (256, 256), (40, 96, 84, 255)); d = ImageDraw.Draw(im); [d.rectangle((x, 0, x + 7, 256), fill=hx('#2f4f48') + (255,)) for x in range(0, 256, 64)]; [d.rectangle((0, y, 256, y + 7), fill=hx('#2f4f48') + (255,)) for y in range(0, 256, 64)]; T['grglass'] = im.convert('RGB'), [4, 4]
    for k, (im, s) in T.items(): u = io.BytesIO(); im.save(u, 'WEBP', quality=84, method=4, exact=True); o[k] = (u.getvalue(), s)
    return o, cell
MASKS = (*T3.MASKS, 'wleaf')
if __name__ == '__main__':
    o, c = textures(); P = Image.new('RGB', (1700, 1500), (120, 124, 126)); x = y = 0
    for k in list(o)[-22:]:
        im = Image.open(io.BytesIO(o[k][0])).convert('RGBA'); im.thumbnail((200, 150)); P.paste(im, (x, y), im); ImageDraw.Draw(P).text((x, y), k, fill=(255, 255, 0)); x += 205
        if x > 1500: x, y = 0, y + 155
    y += 160; x = 0
    for k, v in c.items():
        if k in b.SIGNS:
            im = Image.open(io.BytesIO(o[v[0]][0])).convert('RGBA'); w, h = im.size; im = im.crop((int(v[1] * w), int(v[2] * h), int(v[3] * w), int(v[4] * h))); im.thumbnail((205, 92)); P.paste(im, (x, y), im); x += 211
            if x > 1500: x, y = 0, y + 96
    P.save(sys.argv[1], quality=88)

# 무늬와 간판. 상호·색은 거리뷰(2026.01·04·09)대로, 글자는 비슷한 공개 글꼴. 전화번호·상표 그림·현수막은 넣지 않는다 — epyeon_sign_editor.html에서 이미지로 바꾼다
import os, io, sys, random, importlib.util
import numpy as np
from PIL import Image, ImageDraw
H_ = os.path.dirname(os.path.abspath(__file__)); _s = importlib.util.spec_from_file_location('pr_btex', os.path.join(H_, '../make_prugio/btex.py')); T4 = importlib.util.module_from_spec(_s); _s.loader.exec_module(T4); T3 = T4.T3
b, N, TT, noise, blocks, hx, W, slats, vt, wins, tx = T3.b, T3.N, T3.TT, T3.noise, T3.blocks, T3.hx, T3.W, T3.slats, T3.vt, T3.wins, T3.tx
STL = '#e3e4e4'; ST2 = '#4f4643'
b.SIGNS = {
 # 상가 북쪽 동(길에서 보아 오른쪽 → 왼쪽)
 'ms': (900, 170, '#23201f', [N('명성부동산', '#f3f3f1', .72, 'g8')], []), 'yagu': (900, 260, '#6fb1cf', [N('야구장', '#d8463c', .4, 'g9', cy=.46), N('호프 · 치킨', '#f4f7f8', .22, 'g7', cy=.82)], []), 'kikit': (900, 190, '#262322', [N('Kikit', '#f2f1ee', .34, 'mjb', cx=.24), N('Hair Salon', '#d9d6d0', .2, 'mo5', cx=.84)], []),
 'super': (900, 170, '#1f1d1c', [N('SUPER KITCHEN', '#f4f4f2', .76, 'mo6', cx=.44)], [('e', '#f2b632', .92, .5, .3)]), 'chuk': (900, 170, '#1f5a49', [N('안심축산물전문점', '#e6f2ea', .82, 'g8')], []), 'veg': (900, 170, '#1f3a2a', [N('형제야채', '#7fd06a', .56, 'jua', cx=.6)], [('e', '#e0543c', .14, .5, .2), ('e', '#f0b23c', .24, .5, .2)]), 'emp1': (900, 170, '#8f7068', [N('임 대', '#f0e9e5', .24, 'g7')], []),
 'pila': (900, 140, None, [N('이레인필라테스', '#ffffff', .94, 'g9', sh='#1f1a19')], []), 'piano': (900, 140, None, [N('킨더빌 피아노', '#ffffff', .8, 'g9', sh='#1f1a19')], []), 'yoga': (900, 140, None, [N('시나브로요가', '#ffffff', .8, 'g9', sh='#1f1a19')], []), 'pilaw': (900, 220, '#e3d79a', [N('기구필라테스', '#3a342a', .82, 'g8')], []),
 'choro': (900, 170, '#2a2827', [N('초록마을', '#a9cf6a', .56, 'g8')], [('e', '#6fa83c', .12, .5, .3)]), 'chorop': (220, 220, '#6fa83c', [N('초록', '#f6f7ea', .6, 'jua', cy=.38), N('마을', '#f6f7ea', .6, 'jua', cy=.68)], []),
 # 상가 남쪽 동
 'park': (1200, 150, '#2b2a2a', [N('OUT', '#eceded', .1, 'mo6', cx=.17), N('PARKING', '#eceded', .24, 'mo6', cx=.5), N('IN', '#eceded', .05, 'mo6', cx=.83)], [('e', '#d8483c', .08, .5, .3), ('e', '#4fa05a', .9, .5, .3)]), 'emp2': (900, 170, '#4a4442', [N('임 대', '#d8d2ce', .24, 'g7')], []), 'hair': (900, 190, '#f3f1ed', [N('헤어살롱', '#3a3634', .5, 'g8')], []), 'dm': (900, 190, '#d8232c', [N('동명부동산', '#fdf3ea', .76, 'g9')], []), 'ssodo': (900, 190, '#3a3f9c', [N('쏘도몰', '#f1f1f8', .46, 'jua')], []), 'onj': (900, 190, '#efeae1', [N('온정', '#2f2a26', .22, 'mjb')], []),
 'laund': (900, 220, '#dfe5ea', [N('대림세탁', '#3a5fb0', .74, 'g9')], []), 'cloth': (1200, 200, '#eef1f5', [N('의류패션지원센터', '#2f56a4', .84, 'g8')], [('r', '#2f56a4', 0, .9, 1, 1)]), 'jiap': (700, 200, '#f0ece2', [N('지압원', '#3a6a4a', .6, 'g8')], []), 'pv1': (200, 200, '#e9e9ee', [N('헤어', '#3a3f6a', .6, 'g8', cy=.36), N('살롱', '#3a3f6a', .6, 'g8', cy=.66)], []), 'pv2': (200, 200, '#e46a4a', [N('세탁', '#fdf4ee', .7, 'g9')], []), 'pv3': (200, 200, '#f2b632', [N('반찬', '#3a2f22', .7, 'jua')], []),
 # 단지
 'epg': (1100, 190, None, [N('e편한세상', '#fbf9f7', .94, 'g9', sh='#4a3530')], []), 'epn': (900, 300, '#e27a2e', [N('e편한세상', '#fdf6ee', .84, 'jua')], []), 'cg': (300, 150, None, [N('청구', '#5a4742', .8, 'g8', sh='#d9c1b8')], []),
 'mgmt': (900, 130, '#2b2a2b', [N('관리사무소 · 문고', '#eceded', .8, 'g8')], []), 'fitc': (900, 130, '#2b2a2b', [N('휘트니스센터', '#eceded', .66, 'g8')], []), 'kid': (900, 130, '#2b2a2b', [N('어린이집 · 경로당', '#f3e3a0', .8, 'g8')], []), 'out1': (700, 120, '#2b2a2b', [N('지하주차장 1', '#eceded', .7, 'g8')], []), 'out2': (700, 120, '#2b2a2b', [N('지하주차장 2', '#eceded', .7, 'g8')], []), 'out3': (700, 120, '#2b2a2b', [N('지하주차장 3', '#eceded', .7, 'g8')], []), 'guide': (240, 520, '#33413f', [N('단지 안내', '#e9efec', .74, 'g8', cy=.1), TT('101 – 107', 'mo5', '#cfdad6', .5, .28, .7, .07), TT('108 – 111', 'mo5', '#cfdad6', .5, .42, .7, .07), TT('112 · 113', 'mo5', '#cfdad6', .5, .56, .7, .07), TT('114 · 115', 'mo5', '#cfdad6', .5, .7, .7, .07)], [])}
b.SIGN2 = {}; b.FIXED = {'cg', 'mgmt', 'fitc', 'kid', 'out1', 'out2', 'out3', 'guide', 'emp1', 'emp2', 'park'}; SHOPC = b.SHOPC
NAME = {'epg': 'e편한세상(정문 문주)', 'epn': 'e편한세상(문패벽)', 'ms': '명성부동산', 'chuk': '안심축산물전문점', 'veg': '형제야채', 'super': 'SUPER KITCHEN', 'kikit': 'Kikit Hair Salon', 'yagu': '야구장', 'pilaw': '필라테스(2층 유리)', 'chorop': '초록마을(돌출)', 'pv1': '헤어살롱(돌출)', 'pv2': '세탁(돌출)', 'pv3': '반찬(돌출)', 'choro': '초록마을', 'cloth': '의류패션지원센터'}; sname = lambda k: NAME.get(k) or b.sname(k)
def textures():
    o, cell = T4.textures(); T = {}; q = random.Random(31); f = lambda c, w=256, h=256: Image.new('RGB', (w, h), hx(c))
    slab = lambda cs, n, m, mort, s, g=2, k=5: noise(noise(blocks(512, 512, n, m, mort, cs, g, 0, 0), k, s), 3, s + 1, 5)
    T['epst'] = slab(['#a4837a', '#aa8a80', '#9e7d74', '#a78579'], 5, 6, '#7f625b', 51), [6.0, 3.6]; T['epstd'] = slab(['#8d6a63', '#936f68', '#87655e'], 5, 8, '#6c4f49', 53), [6.0, 3.2]
    im = Image.new('RGB', (512, 256), hx('#6b4a40')); d = ImageDraw.Draw(im); [d.rectangle((x + 2, 0, x + 11, 256), fill=hx(q.choice(['#a65a3c', '#b0643f', '#9a5238', '#b87048', '#8f4b34']))) for x in range(0, 512, 16)]; d.rectangle((0, 0, 512, 20), fill=hx('#8b6a62')); T['eslat'] = noise(im, 5, 55), [4.0, 1.9]
    im = Image.new('RGB', (512, 256), hx('#7d6b48')); d = ImageDraw.Draw(im)
    for i in range(6): x = i * 85 + 5; d.rectangle((x, 6, x + 78, 250), fill=hx(q.choice(['#6f8a86', '#7b9692', '#64807d', '#86a09b']))); d.polygon([(x, 6), (x + 50, 6), (x, 120)], fill=hx('#93aba6')); i % 2 and d.rectangle((x + 18, 84, x + 62, 150), outline=hx('#5a4c30'), width=6)
    T['w_gold'] = noise(im, 3, 57), [5.4, 2.6]; T['wceil'] = noise(slats('#a87c4e', '#c0935f', 10, 59), 4, 59), [2.4, 2.4]
    im = Image.new('RGB', (512, 256), hx('#2d2b2b')); d = ImageDraw.Draw(im); [d.rectangle((x + 5, 8, x + 122, 250), fill=hx(q.choice(['#5d6f70', '#687b7b', '#526465']))) for x in range(0, 512, 128)]; T['w_low'] = noise(im, 3, 61), [6.0, 2.6]
    im = Image.new('RGB', (256, 256), hx('#f2f0ea')); d = ImageDraw.Draw(im); [d.polygon([(x, 0), (x + 32, 0), (x + 32, 256), (x, 256)], fill=hx('#b8654a')) for x in range(0, 256, 64)]; T['vegs'] = im, [1.6, 1.6]; T['bkst'] = slab(['#3a3737', '#403d3d', '#353232'], 5, 6, '#262424', 63), [6.0, 3.6]
    for k, (im, s) in T.items(): u = io.BytesIO(); im.save(u, 'WEBP', quality=84, method=4, exact=True); o[k] = (u.getvalue(), s)
    return o, cell
MASKS = T4.MASKS
if __name__ == '__main__':
    o, c = textures(); P = Image.new('RGB', (1700, 1000), (120, 124, 126)); x = y = 0
    for k in list(o)[-10:]:
        im = Image.open(io.BytesIO(o[k][0])).convert('RGBA'); im.thumbnail((200, 150)); P.paste(im, (x, y), im); ImageDraw.Draw(P).text((x, y), k, fill=(255, 255, 0)); x += 205
        if x > 1500: x, y = 0, y + 155
    y += 160; x = 0
    for k, v in c.items():
        if k in b.SIGNS:
            im = Image.open(io.BytesIO(o[v[0]][0])).convert('RGBA'); w, h = im.size; im = im.crop((int(v[1] * w), int(v[2] * h), int(v[3] * w), int(v[4] * h))); im.thumbnail((205, 92)); P.paste(im, (x, y), im); x += 211
            if x > 1500: x, y = 0, y + 96
    P.save(sys.argv[1], quality=88)

# 무늬와 간판. 상호·색은 거리뷰(2024.10~2026.09)대로, 글자는 비슷한 공개 글꼴. 전화번호·상표 그림·현수막은 넣지 않는다 — seongdong_sign_editor.html에서 이미지로 바꾼다
import os, io, sys, random, importlib.util
import numpy as np
from PIL import Image, ImageDraw
H_ = os.path.dirname(os.path.abspath(__file__)); _s = importlib.util.spec_from_file_location('pr_btex', os.path.join(H_, '../make_prugio/btex.py')); T4 = importlib.util.module_from_spec(_s); _s.loader.exec_module(T4); T3 = T4.T3
b, N, TT, noise, blocks, hx, W, slats, vt, wins, tx = T3.b, T3.N, T3.TT, T3.noise, T3.blocks, T3.hx, T3.W, T3.slats, T3.vt, T3.wins, T3.tx
G = lambda t, bg, fg, w=.76, f='g8', W_=900, H=180: (W_, H, bg, [N(t, fg, w, f)], [])
V = lambda t, bg, fg, f='g8': (200, 220 * len(t), bg, [N(c, fg, .72, f, cy=(i + .5) / len(t)) for i, c in enumerate(t)], [])
T2_ = lambda a, b_, bg, fa, fb: (900, 240, bg, [N(a, fa, min(.86, len(a) * .125), 'g9', cy=.36), N(b_, fb, min(.8, len(b_) * .075), 'g7', cy=.8)], [])
b.SIGNS = {
 # 학교
 'sdh': (1100, 190, None, [N('성동고등학교', '#23305e', .96, 'g8')], []), 'sdhv': (190, 1100, None, [N(c, '#eef0f2', .66, 'g8', cy=(i + .5) / 6) for i, c in enumerate('성동고등학교')], []), 'info': (600, 170, None, [N('정 보 관', '#3a2a24', .8, 'g8')], []), 'gymn': (600, 170, None, [N('체 육 관', '#3a2a24', .8, 'g8')], []),
 'gate': (1500, 150, '#e3e1da', [N('실력과 인성을 갖춘 글로벌리더 육성', '#33445e', .92, 'g8')], []), 'gateb': (240, 700, '#cfcdc6', [N(c, '#3a3a38', .28, 'g8', cy=(i + .7) / 9.2) for i, c in enumerate('성동고등학교후문')], []), 'pool': (240, 900, '#f4f4f0', [N(c, '#d8433a' if i < 3 else '#2f56a4', .54, 'g9', cy=(i + .55) / 6.1) for i, c in enumerate('수영장헬스장')], []),
 'sds': (1500, 170, None, [N('서울신당초등학교', '#f2f2ea', .96, 'g8', sh='#1c3a30')], []), 'sdsg': (1500, 190, '#2f7a5e', [N('서울신당초등학교', '#f4f6ee', .72, 'g8')], []), 'mural': (1500, 260, '#4fb0a8', [N('꿈을 향해 달리자', '#fdfcf2', .6, 'jua')], [('e', '#f0a23c', .1, .5, .7), ('e', '#f2d24a', .9, .5, .7)]),
 'boh': (1000, 170, None, [N('중구보훈회관', '#2f3a4a', .94, 'g8')], []),
 # 퇴계로·난계로 큰 건물
 'star': (1100, 190, None, [N('STAR TOWER', '#5a4636', .96, 'mo6')], []), 'st1': G('이비인후과', '#f2c62e', '#5a2a7a'), 'st2': G('닥터한치과', '#f3f4f4', '#2f6fb0'), 'st3': G('스타약국', '#2f8f5a', '#f6f8ee'), 'brick': (900, 180, None, [N('BRICK HAUS', '#f1ece4', .9, 'mo6', sh='#3a201a')], []), 'jumin': (1000, 170, None, [N('신당5동 주민센터', '#2f4a6a', .94, 'g8')], []),
 'arista': (900, 190, None, [N('ARISTA', '#f0f0ee', .8, 'mo6', sh='#222222')], []), 'cafe': G('Coffee & Wine', '#1d1d1f', '#e9e2d2', .7, 'mo5'), 'bokji': (1200, 170, None, [N('중구종합복지센터', '#2f7a4a', .96, 'g9')], []), 'bokjiv': (180, 1200, None, [N(c, '#2f7a4a', .72, 'g9', cy=(i + .5) / 8) for i, c in enumerate('중구종합복지센터')], []), 'arbre': (900, 180, None, [N('신당 아르브', '#e9ecee', .9, 'g8', sh='#333a40')], []), 'okp': G('옆커폰성지', '#5a3a9a', '#fdf6da', .8, 'g9'), 'sung': G('성광공구', '#e6e6e2', '#c8322c'), 'gopv': V('곱당', '#1c1c1e', '#e9b54a', 'g9'), 'gop': G('곱당', '#1c1c1e', '#e9b54a', .34, 'g9'),
 # 다산로44길
 'super': G('오거리수퍼', '#2f8a5a', '#fdf9e6', .7, 'g9'), 'tok': G('Tok Talk', '#234a38', '#f2ecd8', .5, 'mjb'), 'dsa': G('대성암', '#e9e2d0', '#8a2a22', .5, 'mjb'), 'flower': G('Flower House', '#e79ab4', '#fdf6f8', .8, 'mo6'), 'ppopgi': G('뽑기방', '#2f6fd0', '#fdf26a', .5, 'jua'), 'barber': G('이발소', '#f1f1ee', '#2f4aa0', .5, 'g9'), 'metal': G('금속', '#dfe3e6', '#2f4a7a', .3, 'g9'), 'jh': T2_('정학상사', '의류 부자재', '#5a3a9a', '#f6d94a', '#f3f0fa'),
 # 퇴계로88길
 'mapo': T2_('마포갈비', '30년 전통', '#c8282a', '#fdf3e0', '#f8d86a'), 'jubang': G('주방아울렛', '#f2f2ee', '#2f56a4'), 'podo': G('포도나무복지센터', '#6a4a9a', '#f4f0fa', .86), 'majak': T2_('마작골', '흑염소', '#f2c22e', '#3a2418', '#a8241e'), 'gama': G('가마로강정', '#f3efe6', '#8a2018', .8, 'g9'), 'bok': G('복권판매점', '#d3d6d8', '#c8322c', .8, 'g9'), 'majae': G('마재국수', '#f1ede2', '#3a2a22', .7, 'mjb'), 'donio': G('돈이돈족발', '#f0c12a', '#8a2018', .8, 'g9'), 'nanum': G('나눔사랑방', '#e8f0e4', '#3a7a4a', .74, 'jua'),
 'somang': G('소망약국', '#f4d03a', '#2f56b0', .7, 'g9'), 'kimchi': G('아라김치', '#c8322c', '#fdf4e4', .7, 'jua'), 'bike': G('대주오토바이', '#2f56b0', '#fdf4f0', .86, 'g9'), 'stay': G('스테이원룸텔', '#f1f3f4', '#2f5f8a', .84), 'church': (900, 190, None, [N('한일교회', '#4a4f55', .7, 'g8')], []),
 # 퇴계로90길·다산로42길
 'sin': (900, 190, '#8a3a6a', [N('신당야학', '#fdf6fa', .7, 'g9')], []), 'dodo': G('도도헤어염색', '#f2c62e', '#5a2a22', .86, 'jua'), 'yuk': G('오늘의육식', '#f4f1ea', '#3a2a24', .8), 'yuj': V('유정헤어샵', '#f3f0f4', '#a03a6a'), 'labri': G("L'Abri", '#2f5fb0', '#fbfbf4', .44, 'mjb'), 'word': G('워드패턴', '#f3f0e6', '#c8322c', .7), 'sand': V('산돌교회', '#26282b', '#f1f1ee'), 'chu': T2_('신당제12구역', '개발추진위원회', '#2f5fb0', '#fbfbf4', '#fbf3c0'),
 'cu': (900, 150, '#5f2a8a', [N('CU', '#b9d84a', .3, 'mo6', cx=.5)], [('r', '#9ac83a', 0, 0, 1, .12)]), 'jade': G('옥장식', '#e8842e', '#fdf6e8', .56, 'g9'), 'yeon': (900, 190, None, [N('연우빌라', '#4a2f26', .74, 'g8')], []), 'aq': (900, 190, None, [N('AQ빌딩', '#3a3a3c', .64, 'g8')], []), 'jongju': G('종합주방', '#2f8a5a', '#fbfbf0', .74, 'g9'), 'gk': G('GK kitchen', '#5a3a26', '#f3e9d8', .72, 'mo6'), 'daem': G('대명건업', '#2f56b0', '#fbfbf6', .7, 'g9'), 'swi': G('스위첸 공인중개사', '#4fb0dc', '#fbfdfd', .88),
 # 이름을 읽지 못한 가게에 두루 쓰는 간판
 'g1': G('세탁', '#3f7fc4', '#fbfbf6', .3, 'g9'), 'g2': G('미용실', '#d86a8a', '#fdf6f8', .46, 'jua'), 'g3': G('공인중개사', '#f1f3f4', '#2f56a4', .8, 'g9'), 'g4': G('분식', '#e8842e', '#fdf6e8', .32, 'jua'), 'g5': G('철물', '#4a5a4a', '#f4f1d8', .32, 'g9'), 'g6': G('식당', '#8a2a22', '#fbf0dc', .32, 'g9'), 'g7': G('슈퍼', '#2f8a5a', '#fbfbe8', .32, 'g9'), 'g8': G('커피', '#3a2a24', '#ead8bc', .32, 'mjb'), 'g9': G('봉제', '#5a5f6a', '#f1f1ee', .32, 'g8'), 'g10': G('인쇄', '#2f3f6a', '#f3f3ee', .32, 'g8')}
b.SIGN2 = {}; b.FIXED = {'info', 'gymn', 'gateb', 'jumin'}; SHOPC = b.SHOPC
NAME = {'dsa': '대성암', 'mapo': '마포갈비', 'majak': '마작골 흑염소', 'chu': '개발추진위원회', 'jh': '정학상사', 'gopv': '곱당(세로)', 'bokjiv': '중구종합복지센터(세로)', 'pool': '수영장·헬스장', 'cu': 'CU', 'yuj': '유정헤어샵', 'sand': '산돌교회'}; sname = lambda k: NAME.get(k) or (b.SIGNS[k][3][0][0] if isinstance(b.SIGNS[k][3][0][0], str) and len(b.SIGNS[k][3][0][0]) > 1 else b.sname(k))
def textures():
    o, cell = T4.textures(); T = {}; q = random.Random(41); f = lambda c, w=256, h=256: Image.new('RGB', (w, h), hx(c))
    slab = lambda cs, n, m, mort, s, g=2, k=5: noise(noise(blocks(512, 512, n, m, mort, cs, g, 0, 0), k, s), 3, s + 1, 5)
    T['bkst'] = slab(['#3a3737', '#403d3d', '#353232'], 5, 6, '#262424', 63), [6.0, 3.6]; im = Image.new('RGB', (512, 256), hx('#2d2b2b')); d = ImageDraw.Draw(im); [d.rectangle((x + 5, 8, x + 122, 250), fill=hx(q.choice(['#5d6f70', '#687b7b', '#526465']))) for x in range(0, 512, 128)]; T['w_low'] = noise(im, 3, 61), [6.0, 2.6]
    im = f('#3f8a4a', 512, 512); d = ImageDraw.Draw(im); [d.rectangle((x, 0, x + 63, 512), fill=hx('#4a9655')) for x in range(0, 512, 128)]; T['courtg'] = noise(im, 5, 71), [16, 16]; T['courtn'] = noise(f('#3f5a94'), 5, 73), [8, 8]; T['rubberr'] = noise(f('#a8473c'), 6, 75), [6, 6]; T['clay'] = noise(f('#c2764a'), 6, 77), [7, 7]
    T['obrick'] = slab(['#b9694a', '#c07352', '#ad5f42', '#b56e50'], 10, 26, '#94705c', 79), [2.4, 2.4]; T['bbrick'] = slab(['#c9ab86', '#d1b48f', '#bf9f7a'], 10, 26, '#a68c6e', 81), [2.4, 2.4]; T['pbrick'] = slab(['#cf9a86', '#d6a491', '#c68f7b'], 10, 26, '#ad8474', 83), [2.4, 2.4]; T['gpan'] = slab(['#c9ccca', '#d0d3d1', '#c2c5c3'], 4, 8, '#a5a8a6', 85), [6.4, 6.4]
    im = Image.new('RGB', (256, 256), hx('#4b5158')); d = ImageDraw.Draw(im); [d.line([(x, 0), (x, 256)], fill=hx('#3a3f45'), width=3) for x in range(0, 256, 32)]; T['dpan'] = noise(im, 3, 87), [4, 4]
    im = Image.new('RGB', (512, 256), hx('#e9e7e0')); d = ImageDraw.Draw(im); [(d.rectangle((x + 5, 10, x + 122, 246), fill=hx(q.choice(['#5b8a92', '#67969d', '#517f88']))), d.polygon([(x + 5, 10), (x + 70, 10), (x + 5, 130)], fill=hx('#7eaab0')), d.line([(x + 5, 90), (x + 122, 90)], fill=hx('#d9d8d2'), width=6)) for x in range(0, 512, 128)]; T['w_sch'] = im, [6.4, 2.0]
    im = Image.new('RGB', (512, 512), hx('#c9d2d6')); d = ImageDraw.Draw(im); [(d.rectangle((x + 4, y + 4, x + 124, y + 124), fill=hx(q.choice(['#4a6f8a', '#547b97', '#42657f', '#5f88a3'])))) for x in range(0, 512, 128) for y in range(0, 512, 128)]; T['cwg'] = im, [5.6, 6.4]
    im = Image.new('RGB', (512, 512), hx('#2f4f86')); d = ImageDraw.Draw(im); [d.rectangle((x, 0, x + 6, 512), fill=hx('#9fb8dc')) for x in range(0, 512, 32)]; T['bglass'] = im, [8, 8]
    im = Image.new('RGB', (256, 256), hx('#8f9493')); d = ImageDraw.Draw(im); [d.rectangle((0, y, 256, y + 5), fill=hx('#7b807f')) for y in range(0, 256, 32)]; [d.rectangle((x, 0, x + 8, 256), fill=hx('#a9adac')) for x in (0, 128)]; T['nwall'] = noise(im, 3, 89), [4, 4]
    a = Image.new('RGBA', (256, 256), (0, 0, 0, 0)); d = ImageDraw.Draw(a); [d.rectangle((x + 8, 10, x + 24, 256), fill=hx('#9ccf3f') + (255,)) for x in range(0, 256, 42)]; [d.rectangle((0, y, 256, y + 12), fill=hx('#8fc236') + (255,)) for y in (50, 200)]; T['lfence'] = a, [1.8, 1.5]
    a = Image.new('RGBA', (256, 256), (0, 0, 0, 0)); d = ImageDraw.Draw(a); [d.rectangle((x + 10, 20, x + 20, 256), fill=hx('#eab42c') + (255,)) for x in range(0, 256, 42)]; [d.rectangle((0, y, 256, y + 16), fill=hx('#eab42c') + (255,)) for y in (12, 190)]; T['yrail'] = a, [1.8, 1.1]
    im = f('#e6b4a4', 1024, 160); d = ImageDraw.Draw(im); cs = ['#e79aa6', '#f0cf6a', '#5fb8ae', '#e89a5a', '#8ac0dc', '#a9c96a']
    for i in range(13): x = i * 84; d.ellipse((x - 60, 30 + 40 * (i % 2), x + 80, 220), fill=hx(cs[i % 6])); d.ellipse((x - 10, 20, x + 26, 56), fill=hx(cs[(i + 3) % 6]))
    T['mural_'] = noise(im, 3, 91), [12, 1.7]
    for k, (im, s) in T.items(): u = io.BytesIO(); im.save(u, 'WEBP', quality=84, method=4, exact=True); o[k] = (u.getvalue(), s)
    return o, cell
MASKS = (*T4.MASKS, 'lfence', 'yrail')
if __name__ == '__main__':
    o, c = textures(); P = Image.new('RGB', (1700, 1000), (120, 124, 126)); x = y = 0
    for k in list(o)[-20:]:
        im = Image.open(io.BytesIO(o[k][0])).convert('RGBA'); im.thumbnail((200, 150)); P.paste(im, (x, y), im); ImageDraw.Draw(P).text((x, y), k, fill=(255, 255, 0)); x += 205
        if x > 1500: x, y = 0, y + 155
    y += 160; x = 0
    for k, v in c.items():
        if k in b.SIGNS:
            im = Image.open(io.BytesIO(o[v[0]][0])).convert('RGBA'); w, h = im.size; im = im.crop((int(v[1] * w), int(v[2] * h), int(v[3] * w), int(v[4] * h))); im.thumbnail((205, 92)); P.paste(im, (x, y), im); x += 211
            if x > 1500: x, y = 0, y + 96
    P.save(sys.argv[1], quality=88)

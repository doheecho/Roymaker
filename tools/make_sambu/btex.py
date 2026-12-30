# 무늬와 간판. 상호·전화번호·색은 거리뷰 사진대로, 글자는 비슷한 공개 글꼴. 상표 도안(로고 그림)은 넣지 않는다 — sambu_sign_editor.html에서 이미지로 바꾼다
import os, io, sys, random, importlib.util
from math import *
from PIL import Image, ImageDraw
H_ = os.path.dirname(os.path.abspath(__file__)); _s = importlib.util.spec_from_file_location('ts_btex', os.path.join(H_, '../make_tenshill/btex.py')); T1 = importlib.util.module_from_spec(_s); _s.loader.exec_module(T1)
b, N, TT, noise, blocks, hx, W, slats = T1.b, T1.N, T1.TT, T1.noise, T1.blocks, T1.hx, T1.W, T1.slats
from PIL import ImageFont
_sg = b.put.__globals__; _ft = _sg['ft']; _sg['ft'] = lambda k, s, z: ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', z, index=0) if k == 'jp' else _ft(k, s, z)      # 일본 글자
vt = lambda s, col, bg, w=150, h=640, f='g9', wd=.74, ht=.94, sp=(): (w, h, bg, [TT(s, f, col, .5, .5, wd, ht, v=1)], list(sp))
b.SIGNS = {
 # 솔바이올린 건물
 'solv': (760, 110, '#f4f5f1', [N('솔바이올린', '#2f6b3a', .44, 'g9', cx=.3), N('직장인 전문학원', '#3b3f3c', .42, 'g8', cx=.76)], []), 'artei': (420, 230, '#b9a3cf', [N('Artei', W, .7, 'nu', bold=.03)], []), 'hak': (420, 120, '#f6f3ea', [N('학다방', '#e2701f', .56, 'yeon')], []), 'hakv': vt('학다방', '#e2701f', '#f6f3ea', 130, 420, 'yeon'),
 'hp': (520, 110, '#1f6fb0', [N('HP 공인서비스 지정점', W, .86, 'g8')], []), 'lotto': (520, 110, '#f3c62f', [N('복권판매점', '#b3261f', .66, 'g9', cx=.6)], [('e', '#e24a35', .1, .5, .3), ('e', '#2f8a43', .19, .5, .3)]), 'printit': (520, 110, '#f7f8f8', [N('프린트잇', '#2458a8', .56, 'g9')], []), 'open24': (200, 90, '#1c1f22', [N('24h OPEN', '#f0d24a', .86, 'mo6')], []),
 # 파인만학원
 'fein': (900, 150, '#eef1f4', [N('파인만학원', '#1f4e96', .78, 'g9')], []), 'feinh': (720, 130, '#1f4e96', [N('압구정파인만', W, .5, 'g9', cx=.3), N('성동고등관', '#f4d75a', .34, 'g9', cx=.77)], []), 'feinm': (720, 130, '#1f4e96', [N('압구정파인만', W, .5, 'g9', cx=.3), N('성동초중관', '#f4d75a', .34, 'g9', cx=.77)], []), 'feinw': (1100, 110, '#2a62b4', [N('수학 · 과학 전문  파인만학원', W, .86, 'g8')], []),
 'jeon': (460, 110, '#f5efdc', [N('전주식당', '#b3261f', .74, 'g9')], []), 'jeonb': (300, 220, '#f0c62c', [N('전주집', '#7a1d18', .8, 'yeon', cy=.38)], []),
 # 쾌한의원 건물
 'kwae': (700, 130, '#f6f6f2', [N('쾌한의원', '#1f7a4a', .62, 'g9', cx=.56)], [('e', '#1f7a4a', .12, .5, .34), ('e', '#f6f6f2', .12, .5, .22)]), 'chuna': (700, 300, '#1f7a4a', [N('추나 요법', W, .6, 'g9', cy=.3), N('교통사고 보험', '#f4e25a', .74, 'g9', cy=.7)], []), 'hermo': (460, 110, '#26211f', [N('Hermo', '#e8d9b8', .46, 'mjb', cx=.34), N('에르모', '#e8d9b8', .28, 'g7', cx=.78)], []), 'diu': (520, 110, '#f3e6ea', [N('디유에스테틱', '#8d3f5a', .8, 'g8')], []), 'osorok': (460, 110, '#f4f1e8', [N('오소록', '#4a3a2c', .4, 'pen')], []),
 'gacha': (900, 150, '#f8f8f6', [N('GACHA SHOP', '#d8352f', .84, 'bhs')], []), 'qanto': (420, 130, '#1b1c1e', [N('QANTO', '#f1efe8', .72, 'mo6')], []),
 'lime': (900, 160, '#1f5fb4', [N('라임 LED조명 인테리어', W, .7, 'g9', cx=.39), N('T.2299-8080', '#f4e25a', .17, 'g9', cx=.89)], []), 'bogeum': (460, 130, '#2468b8', [N('보금사', W, .6, 'g9')], []), 'pcafe': (700, 140, '#1f4f94', [N('PRINT CAFE', W, .62, 'mo6', cx=.38), N('24', '#f0d24a', .2, 'mo6', cx=.86)], []),
 # 갈색 벽돌 건물
 'hwasil': (560, 120, '#f2ead8', [N('화실, 숨', '#4a3326', .6, 'mjb')], []), 'soom': (560, 100, None, [N('SOOM SPACE', '#f0e6d2', .84, 'mo5', sh='#3a231a')], []), 'skool': (900, 150, '#20386e', [N('SKOOLLOOKS', W, .46, 'mo6', cx=.29), N('스쿨룩스 학생복', '#f4d75a', .42, 'g9', cx=.76)], []), 'drawy': (560, 120, '#1d1d1f', [N('DRAWYBODY', '#f3f1ea', .8, 'mo5')], []),
 'stay': (700, 130, '#f0f1f1', [N('284스테이', '#25526e', .46, 'g9', cx=.29), N('원룸텔', '#c2452f', .3, 'g9', cx=.76)], []), 'stayv': vt('원룸텔', W, '#c2452f', 140, 460), 'root': (460, 120, '#17181a', [N('루트 PT', '#e6e04a', .7, 'g9')], []), 'iro': (620, 130, '#2a1d17', [N('이로 이자카야', '#f0dcb0', .7, 'mjb')], []), 'izaka': (420, 230, '#a5281f', [N('いざかや', '#f7efe0', .78, 'jp')], []),
 # 분홍 2층 줄
 'happy': (520, 120, '#f5d9df', [N('해피하우스', '#b23a5a', .74, 'jua')], []), 'chick': (720, 130, '#1f56a8', [N('치킨팩토리', '#f7d63c', .6, 'yeon')], []), 'calli': (460, 120, '#f8f6f0', [N('Calli', '#2a2a2a', .42, 'nu', bold=.02)], []), 'angel': (460, 120, '#f4f7fb', [N('엔젤', '#3f7fc4', .4, 'jua')], []), 'cu': (620, 120, '#f4f5f3', [N('CU', '#6a3a96', .16, 'fib', bold=.03)], [('r', '#6a3a96', 0, 0, 1, .16), ('r', '#a5c93d', 0, .86, 1, 1)]),
 'vet': (1000, 130, None, [N('한양동물메디컬센터', '#26343d', .84, 'g9', sh='#d6d9da')], []), 'vete': (900, 80, None, [N('HANYANG ANIMAL MEDICAL CENTER', '#2d4a5a', .94, 'mo5')], []), 'vetv': vt('동물메디컬센터', W, '#1f6f86', 130, 700),
 # 안내판(바꾸지 않음)
 'gate': (900, 260, '#2456a6', [N('어서오십시요', W, .5, 'g8', cy=.24), N('서울숲 삼부아파트 정문', '#f7e25a', .88, 'g9', cy=.66)], [('b', '#e9eef8', .008, .03, .992, .97, .02, .008)]), 'pylon': (150, 700, '#1f8f8a', [TT('삼부아파트', 'g9', W, .5, .58, .74, .74, v=1), N('SAMBU', W, .8, 'mo6', cy=.09)], []), 'fire': (420, 130, None, [N('소방차 전용', '#f0c62c', .92, 'g9')], []), 'slow': (300, 130, None, [N('천천히', '#f1f1ec', .9, 'g9')], []), 'park': (620, 90, '#2456a6', [N('P', '#f7e25a', .08, 'g9', cx=.1), N('지하주차장', W, .5, 'g9', cx=.52)], []), 'height': (700, 60, '#f3f3ee', [N('높이제한 2.3m', '#c8372c', .5, 'g9')], []),
 'h17': (300, 120, '#f3c62f', [N('제한높이 1.7m', '#1c1c1c', .9, 'g9')], []), 'warn': (300, 200, '#1d2a38', [N('터널안', '#f4e25a', .5, 'g9', cy=.3), N('차량주의', '#f1f1ec', .72, 'g9', cy=.7)], []), 'h22': (300, 120, '#f3c62f', [N('제한높이 2.2m', '#1c1c1c', .9, 'g9')], []), 'hdg': (560, 90, None, [N('행당지하차도', '#3a3a38', .9, 'g9')], []), 'sdg': (700, 100, None, [N('성동지하차도', '#3a3a38', .9, 'g9')], []), 'ex7': (260, 130, '#f1f2f0', [N('7', '#1f7a4a', .2, 'mo6', cx=.22), N('왕십리역', '#26292b', .52, 'g9', cx=.66)], []), 'ex4': (420, 100, '#1f2a30', [N('4 · 5', '#f4d23a', .24, 'mo6', cx=.2), N('왕십리역', W, .46, 'g9', cx=.66)], []), 'ex61': (420, 100, '#1f2a30', [N('6 - 1', '#f4d23a', .24, 'mo6', cx=.2), N('왕십리역', W, .46, 'g9', cx=.66)], []),
 'sqr': (620, 120, None, [N('왕십리역광장', '#26292b', .9, 'g9')], []), 'mdm': (420, 240, '#6b4a34', [N('행당마을마당', '#f4ecd8', .84, 'g9', cy=.36), N('성동구', '#e6d8b8', .3, 'g8', cy=.76)], []), 'ptower': (420, 90, '#2456a6', [N('P  왕십리역 주차장', W, .88, 'g9')], [])}
b.SIGN2 = {}; b.FIXED = {'gate', 'pylon', 'fire', 'slow', 'park', 'height', 'h17', 'h22', 'warn', 'hdg', 'sdg', 'ex7', 'ex4', 'ex61', 'sqr', 'mdm', 'ptower'}; SHOPC = b.SHOPC; NAME = {'open24': '24h OPEN', 'izaka': 'いざかや(이자카야)', 'vete': 'HANYANG ANIMAL MEDICAL CENTER'}; sname = lambda k: NAME.get(k) or b.sname(k)
def shopfront(fr, body, q, n=4, door=1, lit=.5):         # 1층 가게 유리(문 하나, 안쪽 물건)
    im = Image.new('RGB', (n * 128, 384), hx(fr)); d = ImageDraw.Draw(im)
    for i in range(n):
        x = i * 128; c = hx(q.choice(['#e8d6a8', '#d9c48e'] if q.random() < lit else ['#5c6b72', '#4d5b62', '#6a7a80'])); d.rectangle((x + 6, 70, x + 121, 374 if i == door else 330), fill=c); d.rectangle((x + 6, 8, x + 121, 62), fill=tuple(int(v * .8) for v in c))
        for _ in range(6): a = q.uniform(x + 8, x + 100); e = q.uniform(150, 300); d.rectangle((a, e, a + q.uniform(10, 26), e + q.uniform(14, 46)), fill=hx(q.choice(['#c9b08a', '#b8603a', '#e8ecec', '#f2e6c8', '#6f8f62', '#caa24a', '#4f6f88', '#a83f3f'])))
        for y in (140, 200, 260): i != door and d.line((x + 8, y, x + 119, y), fill=tuple(int(v * .75) for v in c), width=3)
        if i != door: d.rectangle((x + 6, 336, x + 121, 374), fill=hx(body))
        else: d.rectangle((x + 104, 200, x + 110, 270), fill=hx('#d7dadb'))
        d.polygon([(x + 6, 70), (x + 70, 70), (x + 6, 220)], fill=tuple(min(255, v + 16) for v in c))
    return noise(im, 4, q.randint(0, 99))
def wins(fr, gl, q, n=4, wall=None, lay=(.24, .86)):    # 위층 창 한 층
    im = Image.new('RGB', (n * 96, 256), hx(wall or fr)); d = ImageDraw.Draw(im)
    for i in range(n):
        x = i * 96; c = hx(q.choice(gl)); y0, y1 = int(256 * (1 - lay[1])), int(256 * (1 - lay[0])); g = 5 if not wall else 12; d.rectangle((x + g - 4, y0 - 4, x + 96 - g + 4, y1 + 4), fill=hx(fr)); d.rectangle((x + g, y0, x + 96 - g, y1), fill=c); d.polygon([(x + g, y0), (x + 62, y0), (x + g, y1 - 30)], fill=tuple(min(255, v + 20) for v in c)); d.line((x + 48, y0, x + 48, y1), fill=hx(fr), width=4); q.random() < .4 and d.rectangle((x + g, y0, x + 96 - g, y0 + q.randint(20, 80)), fill=tuple(int(v * .5 + 110) for v in c))
    return noise(im, 4, q.randint(0, 99))
def textures():
    o, cell = T1.textures(); T = {}; R = random.Random; f = lambda c, s=256: Image.new('RGB', (s, s), hx(c))
    def slab(cs, n, m, mort, s, w=512, h=512, g=2, k=6): return noise(noise(blocks(w, h, n, m, mort, cs, g, 0, 0), k, s), 4, s + 1, 5)
    # 광장 줄무늬(남북으로 뻗고 밝은 띠·어두운 띠가 번갈아)
    q = Image.new('RGB', (512, 512)); d = ImageDraw.Draw(q); r = R(3)
    for i in range(8):
        for j in range(8): c = r.choice(['#c3bfb7', '#cac6be', '#bdb9b1'] if i < 4 else ['#8c8a87', '#858380', '#939190']); d.rectangle((i * 64, j * 64, i * 64 + 63, j * 64 + 63), fill=hx(c)); d.rectangle((i * 64, j * 64, i * 64 + 63, j * 64 + 63), outline=tuple(int(v * .9) for v in hx(c)))
    T['stripe'] = noise(q, 5, 4), [4.23, 4.23]; T['gran1'] = slab(['#bcb8b0', '#c4c0b8', '#b4b0a8'], 6, 6, '#a29e97', 5), [4.2, 4.2]; T['gran2'] = slab(['#d6d2ca', '#8f8d8a', '#cfcbc3'], 6, 6, '#a8a49c', 8), [3.6, 3.6]
    T['rubberd'] = noise(noise(f('#3f4543'), 12, 3), 8, 4, 5), [6, 6]; T['greenw'] = noise(noise(f('#4f7d5b'), 8, 3), 6, 4, 6), [5, 5]; T['walkg'] = slab(['#a9a7a2', '#b1afaa', '#a19f9a', '#aba49a'], 12, 12, '#8f8d88', 12), [3.2, 3.2]; T['mosaic'] = slab(['#b9a489', '#c4b196', '#a8917a', '#b3a79a', '#9f8a78'], 12, 12, '#8d7d6c', 14), [3.0, 3.0]
    T['rbrickp'] = slab(['#a8604c', '#b06a55', '#9c5745', '#b57560'], 12, 12, '#8d5545', 60), [2.4, 2.4]
    T['rampf'] = noise(slats('#77767200'[:7], '#8a8984', 10, 6), 4, 7), [1.6, 1.6]; T['forest'] = noise(noise(noise(f('#5a6b3e'), 16, 5), 14, 6, 6), 8, 7, 12), [8, 8]
    T['tilew'] = slab(['#e4e3de', '#dcdbd6', '#e9e8e3'], 10, 20, '#c3c1bb', 20), [4, 4]; T['alu'] = slab(['#b9bfc4', '#c1c7cb', '#b1b7bc'], 4, 4, '#8f969b', 21, k=3), [4.8, 4.8]; T['gtile'] = slab(['#8f9192', '#979a9b', '#878a8b'], 8, 12, '#74777a', 22), [4.2, 4.2]
    T['redb'] = noise(blocks(512, 512, 8, 24, '#b8aa9c', ['#9a4a36', '#a45540', '#8f4331', '#ab5e47'], 3, 1, 0), 6, 23), [1.9, 1.9]; T['brnb'] = noise(blocks(512, 512, 8, 24, '#8d7c6e', ['#6b3a2b', '#744233', '#5f3326', '#7c4a39'], 3, 1, 0), 6, 24), [1.9, 1.9]; T['greyb'] = noise(blocks(512, 512, 8, 24, '#a7a8a6', ['#7c7f80', '#868a8b', '#737677', '#8e9192'], 3, 1, 0), 5, 25), [1.9, 1.9]
    T['cpanel'] = slab(['#a7a8a7', '#aeafae', '#a0a1a0'], 3, 3, '#878887', 26, k=4), [5.4, 4.2]; T['pinkw'] = noise(noise(f('#dcaeb0'), 5, 27), 5, 28, 8), [6, 6]; T['beigew'] = noise(noise(f('#d5c7ab'), 5, 29), 6, 30, 8), [6, 6]; T['corr'] = noise(slats('#8db7cc', '#a3c9da', 16, 31).rotate(90, expand=True), 3, 31), [2.4, 2.4]; T['seam'] = noise(slats('#1c1d1f', '#2e3033', 8, 32).rotate(90, expand=True), 3, 32), [3.2, 3.2]; T['blroof'] = noise(slats('#2a68b0', '#3a7cc6', 10, 33).rotate(90, expand=True), 3, 33), [4, 4]; T['groof'] = noise(noise(f('#4c8a63'), 7, 34), 8, 35, 6), [7, 7]; T['groofc'] = noise(noise(f('#a5a49e'), 7, 36), 8, 37, 6), [7, 7]
    T['utile'] = slab(['#8a8f90', '#92979a', '#828788', '#9a9fa0'], 16, 10, '#70757a', 40), [3.6, 3.6]; T['louvw'] = slats('#5a3a26', '#86603f', 9, 41), [1.2, 1.5]; T['bconc'] = slab(['#cfc4ae', '#d4cab5', '#c8bda7'], 3, 2, '#b2a78f', 42, k=4), [6, 4]
    q = slats('#8d9396', '#a8aeb1', 14, 43); T['nbar'] = q, [2, 2.4]; q = Image.new('RGBA', (512, 256), (190, 214, 218, 90)); d = ImageDraw.Draw(q); d.rectangle((0, 0, 511, 9), fill=(226, 228, 228, 255)); d.rectangle((0, 150, 511, 255), fill=(228, 230, 229, 255)); d.rectangle((0, 0, 11, 255), fill=(200, 204, 205, 255)); d.line((0, 80, 511, 80), fill=(214, 218, 219, 255), width=4); [d.line((x, 0, x - 60, 150), fill=(236, 242, 243, 130), width=6) for x in (140, 170, 400)]; T['signtbar'] = q, [3.2, 1.6]
    q = Image.new('RGBA', (512, 128), (0, 0, 0, 0)); d = ImageDraw.Draw(q); [d.rectangle((0, y, 511, y + 15), fill=hx('#6d4b33') + (255,)) for y in (14, 50, 86)]; [d.rectangle((x, 0, x + 17, 127), fill=hx('#5a3c28') + (255,)) for x in (0, 256)]; T['wfence'] = q, [3.4, .9]; q = Image.new('RGBA', (512, 128), (0, 0, 0, 0)); d = ImageDraw.Draw(q); [d.rectangle((0, y, 511, y + 9), fill=(196, 201, 203, 255)) for y in (4, 46, 86)]; [d.rectangle((x, 0, x + 11, 127), fill=(170, 176, 179, 255)) for x in (0, 256)]; T['prail'] = q, [4, 1.05]
    T['pstall'] = o['park'][0], o['park'][1]
    q = Image.new('RGB', (512, 256), hx('#d8d4c8')); d = ImageDraw.Draw(q); [d.rectangle((0, y, 511, y + 21), fill=hx(c)) for y, c in ((40, '#3f7fc4'), (66, '#f0c62c'), (92, '#3f9a5a'), (118, '#d8553a'))]; T['uband'] = noise(q, 4, 50), [6, 3]
    q_ = R(9); F = {'sf_sol': ('#3f7f3a', '#8d8f8f'), 'sf_grey': ('#4a4d50', '#7f8283'), 'sf_blk': ('#1d1e20', '#3a3b3d'), 'sf_wh': ('#e6e8e8', '#c9cbcb'), 'sf_blu': ('#2458a8', '#d9dcdd'), 'sf_wood': ('#4f3524', '#6b4a34'), 'sf_pur': ('#5e3f8a', '#d9d6df'), 'sf_red': ('#8f2f24', '#c9b9a8')}
    for k, (a, e) in F.items(): T[k] = shopfront(a, e, q_, lit=.25 if k in ('sf_grey', 'sf_blk') else .55), [1, 1]
    G1, G2 = ('#8fa7b4', '#7f98a6', '#9db3be'), ('#5a7383', '#4d6676', '#678092'); T['w_lime'] = wins('#8fc24a', G1, q_, 4, None, (.1, .94)), [1, 1]; T['w_blue'] = wins('#2a62b4', G1, q_, 5, None, (.18, .9)), [1, 1]; T['w_dark'] = wins('#2b2420', ('#3f4a50', '#46535a', '#384348'), q_, 4, None, (.02, .98)), [1, 1]
    for k, a, wl in (('w_tile', '#c9ccce', '#dcdbd6'), ('w_brn', '#e4e2dc', '#6b3a2b'), ('w_gry', '#d5d8d9', '#8a8d8f'), ('w_pink', '#f0ece8', '#dcaeb0'), ('w_beige', '#8a7a64', '#d5c7ab'), ('w_wht', '#a9adb0', '#e4e6e6'), ('w_conc', '#3a3f43', '#a7a8a7'), ('w_red', '#e0ddd6', '#9a4a36')): T[k] = wins(a, G1 if k != 'w_conc' else G2, q_, 3, wl), [1, 1]
    for k, (im, s) in T.items():
        if isinstance(im, bytes): o[k] = (im, s); continue
        u = io.BytesIO(); im.save(u, 'WEBP', quality=84, method=4, exact=True); o[k] = (u.getvalue(), s)
    return o, cell
MASKS = ('bfence', 'wire', 'wfence', 'prail')
if __name__ == '__main__':
    o, c = textures(); P = Image.new('RGB', (1700, 2100), (60, 64, 66)); x = y = 0; own = list(o)[-60:]
    for k in own:
        im = Image.open(io.BytesIO(o[k][0])).convert('RGBA'); im.thumbnail((165, 120)); P.paste(im, (x, y), im); x += 170
        if x > 1600: x, y = 0, y + 125
    y += 130; x = 0
    for i, (k, v) in enumerate(c.items()):
        if v[0].startswith(('sign', 'shopsign')) and k in b.SIGNS:
            im = Image.open(io.BytesIO(o[v[0]][0])).convert('RGBA'); w, h = im.size; im = im.crop((int(v[1] * w), int(v[2] * h), int(v[3] * w), int(v[4] * h))); im.thumbnail((275, 88)); P.paste(im, (x, y), im); x += 282
            if x > 1500: x, y = 0, y + 93
    P.save(sys.argv[1], quality=88); print(len(c), {k: v for k, v in c.items() if k == 'cu'})

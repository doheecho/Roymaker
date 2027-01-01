# 무늬와 간판. 상호는 지도에 나온 이름을 일반 글꼴로만 쓴다(로고 도안은 넣지 않는다 — sforest_sign_editor.html에서 이미지로 바꾼다)
import os, io, random, importlib.util, numpy as np
from PIL import Image, ImageDraw, ImageFilter
H_ = os.path.dirname(os.path.abspath(__file__)); _s = importlib.util.spec_from_file_location('bs_btex', os.path.join(H_, '../make_byeoksan/btex.py')); b = importlib.util.module_from_spec(_s); _s.loader.exec_module(b)
G, W, noise, blocks, hx, tile = b.G, b.W, b.noise, b.blocks, b.hx, b.tile
BL = lambda c='#f2f1ec': c
LG_ = lambda n, *q: ('i', os.path.join(H_, 'logos', n + '.png'), *(q or (0, 0, 1, 1)))      # 저장소 주인이 준 로고 그림
b.SIGNS = {  # 이름: (폭, 높이, 바탕, 글자들, 도형들)
 'logo1': (520, 286, None, [], [LG_('prugio_box')]), 'logo2': (520, 286, None, [], [LG_('prugio_box')]), 'gate2': (760, 138, None, [], [LG_('prugio_gold_3d')]), 'canopy': (620, 120, None, [G('서 울 숲', '#f6f7f4', .8, .84, 'g9', sh='#2c4256')], []),
 # 1차 상가: 북쪽(금호로1길) 왼쪽부터 한성·대우·거성·중앙해장·해피하우징, 남쪽 CU
 'hs': (460, 520, None, [G('한성', '#d3212c', .56, .28, cy=.16, ol='#7d1218', ow=.035), G('부동산', '#f6d92e', .56, .2, cy=.42, ol='#26221a', ow=.14), G('공인중개사사무소', '#e9e9e4', .5, .045, 'g7', cy=.6), G('2293-8945', '#26305c', .9, .19, cy=.78, ol='#ffffff', ow=.05)], [('r', '#2a2c2e', .2, .565, .8, .635), ('b', '#26305c', .01, .67, .99, .895, .01, .03)]),
 'dw': (760, 250, None, [G('대우부동산', '#eef1f4', .94, .46, 'g9', cy=.7, sh='#12303a'), G('공인중개사사무소', '#dfe6e8', .26, .08, 'g7', cx=.66, cy=.28)], [('l', '#f0cf3a', .035, [(.39, .44), (.39, .2), (.45, .06), (.51, .2), (.51, .44), (.39, .44)])]),
 'geo': (1000, 340, None, [G('거성부동산', '#26221e', .68, .42, 'g9', cx=.6, cy=.4, sh='#b9a877'), G('T.02) 2291-0017', '#3a342c', .25, .1, 'g7', cx=.15, cy=.86), G('공인중개사사무소', '#3a342c', .2, .07, 'g7', cx=.84, cy=.87)], [('l', '#e0752c', .04, [(.05, .4), (.16, .08), (.27, .3)]), ('l', '#e0752c', .04, [(.09, .34), (.09, .62)]), ('l', '#e0752c', .035, [(.2, .17), (.2, .08), (.24, .08), (.24, .24)])]),
 'jung': (760, 202, None, [], [LG_('jung')]), 'hp': (1000, 360, '#f2f2ef', [G('해피하우', '#23262b', .62, .34, 'g9', cx=.38, cy=.3), G('징', '#d3212c', .15, .34, 'g9', cx=.79, cy=.3), G('공인중개사사무소', '#3a3d42', .26, .085, 'g7', cx=.74, cy=.58), G('대) 2299-0100', '#d3212c', .68, .22, 'g8', cx=.44, cy=.8)], [('b', '#9fa2a4', .004, .01, .996, .99, .014, .02)]),
 'cu': (1000, 131, None, [], [LG_('cu')]), 'eden': (1000, 120, None, [G('이든필라테스&자이로토닉', '#23282c', .96, .8, 'g9', sh='#9fb4bd')], []),
 'm1c': (1000, 110, None, [G('자이로토닉  이든필라테스', '#a9cad8', .96, .86, 'g8')], []), 'm1d': (700, 130, None, [G('발 레 클 래 식', '#f4f6f6', .94, .8, 'g8', sh='#1e3a50')], []), 'mall1': (900, 130, None, [G('JES ISLAND', '#4b4640', .8, .8, 'mo6')], []),
 # 2차 상가: 금호로에서 보아 왼쪽(남)부터
 'gs': (1000, 140, '#f5f7f8', [G('GS25', '#2a4f9c', .2, .66, 'mo6', cx=.3), G('서울숲푸르지오점', '#3a4046', .3, .36, 'g8', cx=.66)], [('r', '#2f8fc8', 0, 0, .05, 1), ('r', '#3fa06a', .95, 0, 1, 1)]), 'salon': (700, 130, '#26272a', [G('살롱드봉', '#eae3d4', .44, .56, 'mjb', cy=.42), G('HAIR SALON', '#b9a98a', .3, .14, 'mo5', cy=.84)], []),
 'sea': (620, 130, '#1b1d20', [G('해 양', '#f0e2b8', .36, .6, 'yeon', cx=.3), G('호프 · 요리주점', '#d9b36a', .34, .3, 'g8', cx=.72)], [('b', '#8a6a3a', .006, .03, .994, .97, .02, .04)]), 'haru': (700, 130, '#2a2422', [G('하루반상', '#f2e9da', .5, .66, 'yeon', cx=.4), G('금호점', '#d9a24a', .16, .32, 'g8', cx=.8)], []),
 'pru': (760, 230, None, [G('푸르지오', '#26221c', .6, .46, 'g9', cx=.36, cy=.4, ol='#fbf3dc', ow=.05), G('부동산', '#fbf6e6', .24, .24, 'g9', cx=.82, cy=.62, ol='#7a5a1a', ow=.06)], [('l', '#3a2a1a', .05, [(.68, .42), (.82, .12), (.96, .42)])]), 'sfr': (760, 130, '#2f86c0', [G('서울숲 부동산', '#f2f8fb', .6, .6, 'g9', cx=.38), G('공인중개사', '#f2f8fb', .22, .3, 'g8', cx=.84)], []) ,
 'from': (1000, 110, None, [G('FROM HEARTS COFFEE', '#f6f3ec', .98, .86, 'mo6', sh='#5d5a54')], []), 'gold': (760, 200, '#d98a2c', [G('성진', '#fbf3dc', .2, .4, 'g9', cx=.16, cy=.34), G('금나라부동산', '#b3231c', .6, .42, 'g9', cx=.64, cy=.34, ol='#fbf3dc', ow=.05), G('2281-3838 · 2297-7070', '#26221c', .8, .26, 'g8', cy=.78)], []),
 'mateo': (820, 210, '#14161a', [G("Matteo' Travelog", '#d9b76a', .7, .42, 'mjb', cy=.42), G('마테오견문록', '#d9b76a', .2, .14, 'mjb', cx=.72, cy=.8)], [('b', '#b8923f', .01, .04, .99, .96, .016, .06), ('b', '#8a6a2a', .025, .1, .975, .9, .008, .05)] + [('e', '#b8923f', x, y, .05) for x in (.05, .95) for y in (.18, .5, .82)]),
 'kid1': (900, 110, None, [G('서울숲미래연 어린이집', '#3f7f5a', .94, .8, 'jua', sh='#eef0ea')], []), 'kid2': (900, 110, None, [G('구립 서울숲어린이집', '#e07a3a', .94, .8, 'jua', sh='#f3eee6')], []), 'church': (700, 120, None, [G('새행복교회', '#3d4d6b', .9, .8, 'mjb', sh='#eef0f2')], []),
 'inout': (700, 90, '#1d2124', [G('OUT', '#9fd6ec', .16, .5, 'mo6', cx=.2), G('P', '#9fd6ec', .06, .6, 'mo6', cx=.5), G('IN', '#9fd6ec', .1, .5, 'mo6', cx=.8)], []), 'parking': (420, 90, None, [G('Parking', '#e9e7e2', .9, .9, 'mo5')], []), 'height': (700, 60, '#f3f3ee', [G('차고높이제한 2.3M', '#c8372c', .8, .74)], []), 'moon': (560, 150, '#4a3a26', [G('달맞이근린공원', '#f3e6c8', .86, .56, 'mjb')], []), 'parkn': (560, 150, '#5a3d26', [G('푸른어린이공원', '#f3e6c8', .86, .56, 'mjb')], [])}
NAMES = {'logo1': '1차 동 벽 로고', 'logo2': '2차 동 벽 로고', 'gate2': '2차 상가 PRUGIO 글자', 'canopy': '1차 주차장 덮개', 'mall1': '1차 상가 꼭대기', 'jung': '중앙해장', 'cu': 'CU', 'hs': '한성부동산', 'mateo': '마테오견문록', 'pru': '푸르지오부동산'}
b.SIGN2 = {}; b.FIXED = {'moon', 'inout', 'parking', 'height', 'parkn'}; SHOPC = b.SHOPC; sname = lambda k: NAMES.get(k) or b.sname(k)
import importlib.util as _iu
_r = _iu.spec_from_file_location('fac', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_real/fac.py')); FAC = _iu.module_from_spec(_r); _r.loader.exec_module(FAC)
def shopf(s=1, fr='#1c1d1f', gl=('#39474c', '#43535a', '#2e3a3f')):      # 가게 유리문
    q = random.Random(s); im = Image.new('RGB', (512, 384), hx(fr)); d = ImageDraw.Draw(im); w = 512 / 4
    for i in range(4):
        x = i * w; c = hx(q.choice(gl)); d.rectangle((x + 5, 78, x + w - 5, 376), fill=c); d.rectangle((x + 5, 8, x + w - 5, 70), fill=tuple(v + 12 for v in c)); d.polygon([(x + 5, 78), (x + w * .7, 78), (x + 5, 300)], fill=tuple(min(255, v + 14) for v in c))
        for _ in range(3): a = q.uniform(x + 8, x + w - 40); e = q.uniform(130, 330); d.rectangle((a, e, a + q.uniform(12, 34), e + q.uniform(14, 40)), fill=hx(q.choice(['#d9c9a8', '#b8603a', '#c9d2d4', '#e6dfd0', '#7a8f5a', '#caa24a'])))
        if i == 1: d.rectangle((x + w - 16, 200, x + w - 12, 260), fill=hx('#c9cccd'))
    d.rectangle((0, 180, 512, 186), fill=hx('#d7dbdb')); return noise(im, 3, s)
def rail(c=(238, 240, 238), n=22, top=2):
    im = Image.new('RGBA', (512, 160), (*c, 0)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 512, 13), fill=(*c, 255)); d.rectangle((0, 140, 512, 149), fill=(*c, 255)); [d.rectangle((i * 512 / n, 0, i * 512 / n + 6, 160), fill=(*c, 255)) for i in range(n)]; return im
def textures():
    o, cell = b.textures(); T = {}; f = lambda c, s=256: Image.new('RGB', (s, s), hx(c))
    T['gran'] = noise(blocks(512, 512, 4, 4, '#a9a7a2', ['#cbc8c2', '#c3c0ba', '#d2cfc9'], 3, 1, 0), 6, 5), [4.4, 4.4]
    T['gwall'] = noise(noise(blocks(512, 512, 5, 3, '#6e645b', ['#8f8378', '#877b70', '#978b80', '#8b7f76'], 3, 0, 0), 5, 3), 4, 4, 4), [4.8, 3.6]      # 2차 갈색 화강석 옹벽
    T['gdark'] = noise(blocks(512, 512, 8, 4, '#3b3a3a', ['#57555a', '#504e52', '#5d5b5e'], 6, 1, 0), 6, 5), [5, 3.2]
    T['bwall'] = noise(blocks(512, 512, 16, 8, '#6b5148', ['#9a5b45', '#8a4f3c', '#a7694f', '#7d4536', '#b37a5c'], 9, 1.4), 9, 6), [2.6, 2.2]      # 1차 붉은 벽돌
    T['rubber'] = noise(noise(f('#b7764f'), 9, 11), 6, 12, 5), [9, 9]; T['courtg'] = noise(f('#4c8a55'), 7, 45), [9, 9]; q = noise(noise(f('#4d8494'), 9, 11), 7, 12, 6); T['water'] = q, [5, 5]
    q = f('#7a5f49'); d = ImageDraw.Draw(q); [d.rectangle((0, y, 256, y + 3), fill=hx('#4d3b2d')) for y in range(0, 256, 32)]; T['wood'] = noise(noise(q, 9, 9), 7, 10, 3), [1.6, 1.6]
    T['paver'] = noise(blocks(512, 512, 16, 8, '#8f8678', ['#b9ab97', '#ad9f8b', '#c3b6a2', '#a5947f', '#b8a18a'], 6, 1, 1), 5, 7), [3.2, 3.2]; T['stone1'] = noise(blocks(512, 512, 6, 4, '#8f8c86', ['#bdb9b1', '#b4b0a8', '#c6c2ba'], 4, 1, 0), 5, 8), [4.2, 3.2]
    q = f('#3e3d3f'); d = ImageDraw.Draw(q); [d.rectangle((0, y, 256, y + 9), fill=hx('#7b7a7c')) for y in range(4, 256, 24)]; T['louver'] = noise(q, 3, 13), [2, 2.6]
    T['bfence'] = b.t.rail(col=(44, 42, 41), n=26), [2.6, 1.2]; T['wfence'] = rail(), [3, 1.1]
    im = Image.new('RGBA', (512, 384), (150, 176, 178, 120)); d = ImageDraw.Draw(im); d.polygon([(0, 0), (260, 0), (100, 384), (0, 384)], fill=(196, 214, 214, 110)); [d.rectangle(v, fill=(112, 128, 122, 255)) for v in ((0, 0, 14, 384), (0, 0, 512, 10), (0, 186, 512, 194), (0, 374, 512, 384))]; T['signpanel'] = im, [3.2, 2.6]      # 뚝섬로 쪽 방음판
    im = Image.new('RGBA', (256, 256), (70, 130, 178, 205)); d = ImageDraw.Draw(im); [d.rectangle((x, 0, x + 9, 256), fill=(46, 62, 74, 255)) for x in (0, 128)]; d.rectangle((0, 0, 256, 8), fill=(46, 62, 74, 255)); T['signblue'] = im, [2.4, 2.4]      # 1차 주차장 파란 덮개
    q = random.Random(31); im = blocks(1024, 1024, 24, 12, '#8d8c88', ['#bdbbb5', '#b5b3ad', '#c4c2bc', '#b9b6ae'], 31, 1.6, 1); d = ImageDraw.Draw(im)      # 상가 앞 회색 보도블록 + 드문드문 짙은 블록
    for j in range(24):
        for i in range(12):
            if (i * 2 + j % 2 + (j // 2) * 3) % 7 == 0 or q.random() < .05: x, y = (i + (j % 2) / 2) * 1024 / 12, j * 1024 / 24; c = hx(q.choice(['#63625f', '#6d6c69', '#5a5957'])); [d.rectangle((x + 3 + o_, y + 3, x + 1024 / 12 - 3 + o_, y + 1024 / 24 - 3), fill=c) for o_ in (-1024, 0)]
    T['pave2'] = noise(im, 5, 9).resize((512, 512), Image.LANCZOS), [3.6, 3.6]
    H9 = FAC.hill(); [T.__setitem__(f'shop{i}', (H9[f'sf{i}'][0], [1, 1])) for i in range(4)]
    T['bwall'] = FAC.brick(4, 4, FAC.MIXB, '#a08a78', 9, bands=['#c8a27c', '#bf9872', '#d0ad88']), [4, 4]; T['gwall'] = FAC.stone(6, 4.8, 1.2, .6, ['#a69c93', '#a0968d', '#aca299', '#9a9087'], '#7b726a', 12, True, .008, 6), [6, 4.8]; T['gdark'] = FAC.stone(4.8, 3.6, 1.2, .45, ['#4b4f52', '#515558', '#464a4d'], '#2c2e30', 13, True, .01, 9), [4.8, 3.6]; T['gran'] = FAC.stone(4.8, 4.8, 1.2, 1.2, ['#c9c5bd', '#c4c0b8', '#cecac2'], '#a19d95', 14, False, .006, 9), [4.8, 4.8]; T['stone1'] = FAC.stone(4.2, 3.2, 1.05, .8, ['#c4c0b8', '#beb9b1', '#cac6be'], '#9a968f', 15, True, .008, 6), [4.2, 3.2]
    p = FAC.Pn(7.2, 6.6, '#2b3c4a', 21); [p.glass(i * .9 + .025, j * 1.1 + .025, i * .9 + .875, j * 1.1 + 1.075, p.q.choice(['#3a7aa2', '#336f97', '#4788ad']) if j % 3 else '#27546f', p.q.choice(['plain'] * 8 + ['dark', 'blind'])) for i in range(8) for j in range(6)]; T['bcurt'] = p.done(1, 1, 0), [7.2, 6.6]
    p = FAC.Pn(8, 4, '#d9cfc2', 22); [p.R(x, 0, x + .03, 4, '#a99f92') for x in range(8)]; T['beig'] = p.done(3, 1, 3), [8, 4]
    p = FAC.Pn(7.2, 3.3, '#cdc4b6', 23); [p.win(x, .9, x + 1.5, 2.5, 2, '#e9ebe9', '#3f7896') for x in (.9, 4.5)]; p.R(0, 3.27, 7.2, 3.3, '#8f877b'); T['bewin'] = p.done(3, 1, 3), [7.2, 3.3]
    p = FAC.Pn(6, 3.2, '#e2ae1c', 24)
    for x in (0, 1.5, 3, 4.5): p.glass(x + .05, .1, x + 1.42, 3.1, '#8a8460', 'plain'); p.R(x + .15, .5, x + .68, 1.5, '#f3ead0'); p.R(x + .77, .7, x + 1.3, 1.7, '#c98a4a'); p.R(x, 0, x + .05, 3.2, '#54504a')
    T['yshop'] = p.done(0, 1, 0), [6, 3.2]
    for k, (im, s) in T.items(): u = io.BytesIO(); im.save(u, 'WEBP', quality=88, method=4, exact=True); o[k] = (u.getvalue(), s)
    import stex; stex.add(o, cell, b); return o, cell
# ── 아파트 벽 무늬: 가로 2칸 × 세로 4층 ──
PW_, PH_ = 384, 256                                     # 한 칸 px(가로, 세로). 세로 한 층
def _sh(d, x0, y0, x1, y1, c, q): d.rectangle((x0, y0, x1, y1), fill=c); d.polygon([(x0, y0), (x0 + (x1 - x0) * .55, y0), (x0 + (x1 - x0) * .2, y1), (x0, y1)], fill=tuple(min(255, int(v * 1.16) + 5) for v in c))
def win(d, x0, y0, x1, y1, n, fr, gl, q, split=None):    # 미서기 창: n짝, split = 아래 고정창이 시작되는 비율
    d.rectangle((x0 - 5, y0 - 5, x1 + 5, y1 + 7), fill=tuple(int(v * .62) for v in fr)); d.rectangle((x0, y0, x1, y1), fill=fr); w = (x1 - x0) / n
    for i in range(n):
        a, e = x0 + i * w + 6, x0 + (i + 1) * w - 6; parts = [(y0 + 6, y1 - 6)] if not split else [(y0 + 6, y0 + (y1 - y0) * split - 4), (y0 + (y1 - y0) * split + 4, y1 - 6)]
        for p0, p1 in parts:
            c = hx(q.choice(gl)); _sh(d, a, p0, e, p1, c, q)
            if q.random() < .34: d.rectangle((a, p0, e, p0 + (p1 - p0) * q.uniform(.25, .95)), fill=hx(q.choice(['#d9d8cf', '#c9cfcb', '#e4ddcc', '#b9c3c2'])))
def facade(kind, base, seed, gl, fr, rib=None, brick=None):
    q = random.Random(seed); im = Image.new('RGB', (PW_ * 2, PH_ * 4), hx(base)); d = ImageDraw.Draw(im)
    if brick: im = brick.resize((PW_ * 2, PH_ * 4)).convert('RGB'); d = ImageDraw.Draw(im)
    F = hx(fr)
    for j in range(4):
        y = j * PH_
        if rib and not brick: [d.rectangle((0, y + v, PW_ * 2, y + v + 3), fill=hx(rib)) for v in (0, 64, 128, 192)]
        for i in range(2):
            x = i * PW_
            if kind == 'liv': win(d, x + 12, y + 20, x + PW_ - 12, y + 232, 4, F, gl, q, .62); [d.rectangle((x + 16, y + 150 + v, x + PW_ - 16, y + 153 + v), fill=tuple(int(t * .9) for t in F)) for v in (0, 30)]
            if kind == 'bed': win(d, x + 92, y + 52, x + PW_ - 92, y + 200, 2, F, gl, q)
            if kind == 'back':
                win(d, x + 48, y + 70, x + 178, y + 176, 2, F, gl, q); win(d, x + 250, y + 84, x + 320, y + 168, 1, F, gl, q); d.rectangle((x + 200, y + 120, x + 226, y + 168), fill=tuple(int(t * .8) for t in hx(base if not brick else '#8a5a48')))
            if kind == 'stair': win(d, x + 132, y + 60, x + 252, y + 190, 1, F, gl, q)
        d.rectangle((0, y + PH_ - 9, PW_ * 2, y + PH_ - 1), fill=tuple(int(v * .84) for v in hx(base)) if not brick else (96, 62, 50) if base == '#a06a52' else (118, 116, 112))
    return noise(im, 2, seed)
GLA = ('#5f9a92', '#4f8a84', '#6fa9a0', '#467d79', '#85b8ae', '#3f726f'); GLB_ = ('#5d7f86', '#4d6e76', '#6d9096', '#41606a', '#7fa0a4', '#56787a')
def tower_tex(k):                                        # k: 1차 'p'·'c', 2차 'd'. 외벽은 로드뷰 사진대로 그린 make_real/fac.py
    T = FAC.prugio(k == 'd')
    im = Image.new('RGB', (512, 512), hx('#7d5f4c')); d = ImageDraw.Draw(im); q = random.Random(4)
    for j in range(16):
        for i in range(-1, 16): c = hx(q.choice(['#8b6a55', '#84634f', '#93735d', '#7c5c49'])); x = i * 32 + (j % 2) * 16; d.rectangle((x + 1, j * 32 + 3, x + 30, j * 32 + 31), fill=c); d.rectangle((x + 1, j * 32 + 3, x + 30, j * 32 + 6), fill=tuple(min(255, v + 24) for v in c))
    T['rtile'] = noise(im, 4, 3)
    p = FAC.Pn(5.4, 11.6, '#3f5f78', 3); [p.glass(i * .9 + .03, j * 1.45 + .03, i * .9 + .87, j * 1.45 + 1.42, '#3f78a4' if j % 2 else '#3a6c92', 'plain') for i in range(6) for j in range(8)]; im = p.done(1, 1, 0)
    T['cglass'] = noise(im, 2, 4)
    im = Image.new('RGB', (256, 256), hx('#b9b8b2')); T['roof'] = noise(noise(im, 6, 8), 5, 9, 5); im = blocks(512, 512, 8, 4, '#3b3d3c', ['#50565a', '#4a5054', '#565c5f'], 5, 1, 0); T['gdark'] = noise(im, 5, 5); im = Image.new('RGB', (256, 192), hx('#26282a')); d = ImageDraw.Draw(im); [_sh(d, x, 8, x + 112, 184, hx('#47585c'), None) for x in (12, 132)]; d.rectangle((124, 90, 132, 110), fill=hx('#d5d8d8')); T['door'] = im
    o = {}
    for n_, im in T.items(): u = io.BytesIO(); im.save(u, 'WEBP', quality=86, method=5); o[n_] = (u.getvalue(), [1, 1])
    return o
def num_tex(no):                                         # 동 번호(벽 글자) · 현관 PRUGIO 글자
    im = Image.new('RGBA', (512, 256), (0, 0, 0, 0)); b.put(im, G(str(no), '#f4f4f0' if no < 200 else '#5a5c5d', .62, .6, 'g8', cx=.5, cy=.34)) if 0 else None
    a = b.drawn((512, 168, None, [G(str(no), '#f4f4f0' if no < 200 else '#e9eae8', .58, .92, 'g8', sh='#8d877c' if no < 200 else '#5d5f61')], []), 1); e = b.drawn((512, 84, '#ece9e1', [], [LG_('prugio_green', .2, .14, .8, .86)]), 1); im.paste(a, (0, 0)); im.paste(e, (0, 170)); u = io.BytesIO(); im.save(u, 'WEBP', quality=92, exact=True); return u.getvalue()
if __name__ == '__main__':
    t, c = textures(); print(len(t), sum(len(v[0]) for v in t.values()) // 1024, 'KB', list(SHOPC)[:5]); im = Image.new('RGB', (2400, 1100), 'white'); x = 0
    for k in 'pd':
        for n_, (v, _) in tower_tex(k).items():
            if n_ in ('liv', 'bed', 'back', 'side', 'livb', 'sideb'): im.paste(Image.open(io.BytesIO(v)).convert('RGB').resize((200, 530)), (x % 2400, 0 if k == 'p' else 540)); x += 200
        x = 0
    im.save('/home/claude/w/tex.png')

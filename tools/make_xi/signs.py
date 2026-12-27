# 상가 간판 그림 — 거리뷰 사진의 바탕색·글자색·글꼴 모양·글자 자리와 비율에 맞춘다
# (상표 도안과 전화번호는 넣지 않는다. 도안은 geumhoxi_shop_editor.html에서 넣는다)
# 주민센터 글씨: 성동고딕(성동구청이 무료로 배포하는 글꼴, @noonnu/sung-dong-gothic)
# 그 밖의 글꼴: 모두 OFL 공개 글꼴(@fontsource 꾸러미의 woff2) — webfonts/
import os, random
from math import cos, sin
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H_ = os.path.dirname(os.path.abspath(__file__))
FD = {'g5': 'gothic-a1:500', 'g7': 'gothic-a1:700', 'g8': 'gothic-a1:800', 'g9': 'gothic-a1:900', 'mj': 'nanum-myeongjo:400', 'mjb': 'nanum-myeongjo:800', 'dok': 'east-sea-dokdo:400', 'yeon': 'yeon-sung:400', 'bhs': 'black-han-sans:400', 'dh': 'do-hyeon:400', 'jua': 'jua:400', 'pen': 'nanum-pen-script:400', 'mo3': 'montserrat:300', 'mo5': 'montserrat:500', 'mo6': 'montserrat:600', 'nu': 'nunito:700', 'fi': 'fira-sans:700', 'fib': 'fira-sans:800', 'sd': 'sungdong-gothic:800', 'sd7': 'sungdong-gothic:700'}
@lru_cache(None)
def ft(k, s, z):
    n, w = FD[k].split(':'); p = os.path.join(H_, 'webfonts', f'{n}-{s}-{w}-normal.woff2')
    return ImageFont.truetype(p, z) if os.path.exists(p) else None
hx = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
def T(s, font, col, cx, cy, w, h=None, v=0, ol=None, ow=.05, sp=0, sl=0, sh=None, bold=0):
    """글자: 글, 글꼴, 색, 가운데 x·y, 폭, 높이(모두 간판 크기에 대한 비율), v 세로쓰기, ol 테두리색, sp 자간, sl 기울기, sh 그림자색, bold 굵게"""
    return (s, dict(font=font, col=col, cx=cx, cy=cy, w=w, h=h, v=v, ol=ol, ow=ow, sp=sp, sl=sl, sh=sh, bold=bold))
def glyphs(s, o, Z=160):                                 # 글자 한 줄 → (속, 테두리까지) 가리개
    pad = int(Z * .3); ow = int(Z * o['ow']) if o['ol'] else 0; b = int(Z * o['bold'])
    def one(ch):
        f = (ft(o['font'], 'korean', Z) if ord(ch) > 0x2fff or o['font'][:2] == 'sd' else None) or ft(o['font'], 'latin', Z) or ft('g8', 'latin', Z); return f, f.getlength(ch) * (.42 if ch == '·' and o['font'][:2] == 'sd' else 1)
    if o['v']: W, H = Z * 2, int(Z * (len(s) * (1 + max(0, o['sp'])) + 1))
    else: W, H = int(sum(one(c)[1] + Z * o['sp'] for c in s)) + 2 * pad, Z * 2
    M = [Image.new('L', (W, H), 0) for _ in 'ab']; D = [ImageDraw.Draw(m) for m in M]; x, y = pad, int(Z * .8) if o['v'] else int(Z * 1.4)
    for c in s:
        f, L = one(c); p, an = (x - (f.getlength(c) - L) / 2, y), 'ls'
        if o['v']: p, an = (Z - L / 2, y + Z * .37), 'ls'
        D[0].text(p, c, font=f, fill=255, anchor=an, stroke_width=b); D[1].text(p, c, font=f, fill=255, anchor=an, stroke_width=b + ow)
        if o['v']: y += int(Z * (1 + o['sp'])) if c != ' ' else int(Z * .5)
        else: x += L + Z * o['sp']
    if o['sl']: M = [m.transform((W + int(H * o['sl']), H), Image.AFFINE, (1, o['sl'], -H * o['sl'], 0, 1, 0), Image.BICUBIC) for m in M]
    bx = M[1].getbbox(); return [m.crop(bx) for m in M]
def put(im, t):
    s, o = t; W, H = im.size; A, B = glyphs(s, o); w = o['w'] * W; h = o['h'] * H if o['h'] else w * A.height / A.width; w, h = max(1, round(w)), max(1, round(h))
    A, B = [m.resize((w, h), Image.LANCZOS) for m in (A, B)]; p = (round(o['cx'] * W - w / 2), round(o['cy'] * H - h / 2))
    if o['sh']: d = max(2, round(H * .03)); im.paste((*hx(o['sh']), 255), (p[0] + d, p[1] + d), B)
    if o['ol']: im.paste((*hx(o['ol']), 255), p, B)
    im.paste((*hx(o['col']), 255), p, A)
# 도형: r 네모(x0 y0 x1 y1), b 테두리(…, 굵기, 둥글기), e 동그라미(x y 반지름), p 다각형, l 선(굵기, 점들), g 세로 번짐(위색 아래색 y0 y1). 반지름·굵기는 높이 비율
def shape(im, q):
    if q[0] == 'i':                                      # i 그림 파일(이름, x0 y0 x1 y1 안에 비율을 지켜 가운데)
        g = Image.open(os.path.join(H_, 'img', q[1])).convert('RGBA'); w, h = im.size; r = min((q[4] - q[2]) * w / g.width, (q[5] - q[3]) * h / g.height); g = g.resize((round(g.width * r), round(g.height * r)), Image.LANCZOS); im.alpha_composite(g, (round((q[2] + q[4]) / 2 * w - g.width / 2), round((q[3] + q[5]) / 2 * h - g.height / 2))); return
    d = ImageDraw.Draw(im); W, H = im.size; k, c = q[0], (*hx(q[1]), 255)
    if k == 'r': d.rectangle((q[2] * W, q[3] * H, q[4] * W, q[5] * H), fill=c)
    elif k == 'b': d.rounded_rectangle((q[2] * W, q[3] * H, q[4] * W, q[5] * H), radius=q[7] * H, outline=c, width=max(1, round(q[6] * H)))
    elif k == 'e': r = q[4] * H; d.ellipse((q[2] * W - r, q[3] * H - r, q[2] * W + r, q[3] * H + r), fill=c)
    elif k == 'p': d.polygon([(x * W, y * H) for x, y in q[2]], fill=c)
    elif k == 'l': d.line([(x * W, y * H) for x, y in q[3]], fill=c, width=max(1, round(q[2] * H)), joint='curve')
    elif k == 'g':
        a, b = hx(q[1]), hx(q[2])
        for y in range(int(q[3] * H), int(q[4] * H)): t = (y / H - q[3]) / (q[4] - q[3]); d.line((0, y, W, y), fill=(*(round(m + (n - m) * t) for m, n in zip(a, b)), 255))
W, DK = '#ffffff', '#34302f'
def tree(cx, cy, r):                                     # 잎이 색색인 나무(새로 그린 그림)
    R = random.Random(4); br = '#6d5a48'; o = [('l', br, .035, [(cx, cy + r * 1.25), (cx, cy + r * .2)]), ('l', br, .02, [(cx, cy + r * .5), (cx - r * .55, cy - r * .2)]), ('l', br, .02, [(cx, cy + r * .4), (cx + r * .55, cy - r * .3)]), ('l', br, .016, [(cx, cy + r * .3), (cx, cy - r * .6)])]
    for _ in range(46): a, q = R.uniform(-3.3, .15), R.uniform(.35, 1) * r; o.append(('e', R.choice(['#7fa650', '#a8bf4e', '#e0a43c', '#d9793a', '#5f9a86', '#8cb86a']), cx + q * cos(a), cy + q * .95 * sin(a), R.uniform(.016, .03)))
    return o
CARD = [('b', '#55565a', .03, .035, .97, .965, .014, .04)]; bee = lambda x, y: [('e', '#2b2b24', x, y, .012), ('e', '#7a7a3a', x - .07, y - .008, .008)]
wood = lambda n, y0, st: [('e', '#2f8f86', .08, y0 + i * st, .014) for i in range(n)]
G9 = lambda s, col, cx, w, ol, h=.76, **k: T(s, 'g9', col, cx, .5, w, h, ol=ol, ow=.03, sh=DK, **k)      # 벽에 붙은 입체 글자
# 이름: (폭, 높이, 바탕, [글자], [도형: 글자보다 먼저 그림])
S = {
 'gumhobest': (520, 84, None, [T('금호베스트', 'g9', '#f0832a', .54, .5, .84, .84, ol='#7a3a10', ow=.025, sh='#1c1a19')], [('r', '#1e1c1c', 0, .22, 1, .8), ('e', '#e9e4da', .05, .5, .08)]),
 'gumhobestw': (420, 70, '#c9cad6', [T('금호베스트', 'g9', '#23243a', .5, .5, .8, .76, ol=W, ow=.07)], []),
 'gumhobestv': (84, 330, '#f3d516', [T('금호', 'g9', '#1f4a33', .5, .25, .62, .24, v=1), T('베스트', 'g9', '#1f4a33', .5, .73, .62, .4, v=1)], [('r', '#1f4a33', .2, .43, .8, .436), ('r', '#1f4a33', .2, .458, .8, .464)] + bee(.62, .035) + bee(.4, .06) + bee(.7, .075) + bee(.5, .095)),
 'jaibds': (420, 70, '#141617', [T('금호자이', 'g7', '#3aa08e', .34, .5, .42, .56), T('부동산', 'g9', '#f4f4f1', .73, .52, .31, .58)], []),
 'pyeonan': (640, 92, None, [G9('편안', '#ea7a35', .21, .2, '#f6e6d6', .8), G9('공인중개사', '#5b9fc6', .63, .56, '#e4eef4', .8)], [('r', '#4d4743', .08, .36, .95, .74), ('e', '#ea7a35', .045, .5, .36), ('e', '#f6e6d6', .045, .5, .2), ('e', '#ea7a35', .045, .5, .1)]),
 'bdsv': (76, 260, '#b3181f', [T('부동산', 'g9', '#f6f1ee', .5, .47, .62, .66, v=1)], [('r', '#d9d2cc', 0, 0, .04, 1), ('r', '#e8c9c6', .16, .88, .84, .892)]),
 'jonghap': (360, 70, '#d4ebf7', [T('금호종합공사', 'g7', '#3b86bd', .47, .5, .8, .6)], [('r', '#8ec6e6', 0, 0, 1, .07), ('r', '#8ec6e6', 0, .93, 1, 1)]),
 'essel': (560, 100, None, [T('에셀트리', 'g8', '#2c6a4c', .37, .42, .7, .76, ol='#dfeee4', ow=.05, sp=.22, sh='#211f1e'), T('가베 수학교습소', 'g8', '#f3f3ef', .87, .82, .24, .2)], [('r', '#1d1b1b', .73, .68, 1, .97), ('r', '#1d1b1b', .02, .34, .8, .56)]),
 'essel2': (460, 70, '#d3d3e0', [T('에셀트리', 'g9', '#2d5140', .38, .5, .34, .6), T('가베 수학교습소', 'g7', '#39404a', .76, .56, .36, .36)], [('l', '#6d6a58', .06, [(.1, .8), (.1, .35)]), ('e', '#7fa650', .1, .36, .2), ('e', '#d9973a', .13, .3, .1), ('e', '#5f9a86', .075, .28, .1)]),
 'esselw1': (165, 150, '#f6f5ee', [T('에셀트리', 'g8', '#3f5a48', .69, .52, .46, .13), T('가베 수학교습소', 'g7', '#4a4d50', .69, .66, .44, .075)], CARD + tree(.27, .46, .2)),
 'esselw2': (165, 150, '#f6f5ee', [T('가 베', 'g9', '#232426', .5, .27, .42, .2), T('&', 'g9', '#232426', .5, .52, .13, .15), T('보드게임', 'g9', '#232426', .5, .76, .74, .21)], CARD),
 'esselw3': (165, 150, '#f6f5ee', [T('교육상담', 'g9', '#232426', .5, .42, .76, .2), T('상담 문의', 'g7', '#4a4d50', .55, .67, .38, .09)], CARD + [('e', '#6b6e75', .27, .67, .055), ('l', '#f6f5ee', .02, [(.255, .645), (.262, .68), (.285, .69)])]),
 'gonga': (150, 210, '#f3f6f4', [T('금호종합공사', 'g8', W, .5, .072, .74, .075)] + [T(a, 'g7', '#2f8f86', .53, .24 + i * .165, .74, .1) for i, a in enumerate(('도      장', '바  닥  재', '도      배', '조      명', '샷      시'))], [('r', '#2f9087', 0, 0, 1, .145)] + wood(5, .24, .165)),
 'gongb': (150, 210, '#f3f6f4', [T('설비종합공사', 'g8', W, .5, .072, .74, .075)] + [T(a, 'g7', '#2f8f86', .53, .27 + i * .2, .74, .1) for i, a in enumerate(('도기타일', '씽  크  대', '방      수', '철거공사'))], [('r', '#2f9087', 0, 0, 1, .145)] + wood(4, .27, .2)),
 'careroom': (92, 380, '#b79ccb', [T('모발 관리', 'g8', '#3a3140', .5, .17, .72, .045), T('hair care', 'mo6', '#4b4054', .5, .205, .56, .02), T('얼굴 관리', 'g8', '#3a3140', .5, .7, .72, .045), T('skin care', 'mo6', '#4b4054', .5, .735, .56, .02)], [('b', '#a88bbd', .02, .005, .98, .995, .004, .01), ('r', '#f0ecf4', .22, .42, .78, .445)]),
 'ttuk': (92, 420, '#f2eeea', [T('Since 2002', 'nu', '#4a4a52', .5, .075, .84, .034, ol=W, ow=.09), T('뚝방전설', 'dok', '#c01f2b', .44, .42, .72, .54, v=1, sp=-.12, bold=.022), T('포차', 'g7', '#f2eeea', .86, .67, .19, .1, v=1, ol='#6d6a6c', ow=.05), T('포장·배달', 'g9', '#f5cf2a', .5, .84, .82, .055, ol='#7d1410', ow=.04)], [('g', '#8a6f63', '#a9aac4', 0, .05), ('g', '#a9aac4', '#f2eeea', .05, .17), ('r', '#c3372c', .04, .8, .96, .88), ('r', '#46464c', .12, .765, .88, .77), ('r', '#2f3034', .08, .925, .92, .932)]),
 'ttuk2': (420, 76, '#2a2322', [T('뚝방전설', 'dok', '#e9dfca', .5, .5, .66, .84, bold=.02)], []),
 'salon': (92, 380, '#f1f0f2', [T('도그마살롱', 'mjb', '#26262a', .5, .37, .5, .58, v=1, bold=.008)] + [T(a, 'mjb', '#3b3b40', .5, .72 + i * .045, w, .027) for i, (a, w) in enumerate((('애견미용', .5), ('(가위컷 전문)', .7), ('애견스파', .5), ('애견용품', .5)))], []),
 'salon2': (460, 90, None, [T('도그마살롱', 'mjb', '#f1efe9', .5, .5, .86, .82, bold=.012, sh=DK)], [('r', '#4a4542', .05, .4, .95, .62)]),
 'nail': (80, 260, '#3d2f6d', [T('맨틱네일', 'mjb', W, .5, .5, .56, .78, v=1)], []),
 'anycar': (670, 80, None, [T('애니카랜드', 'bhs', '#2b3f97', .21, .5, .41, .7, sl=.2, ol='#e6e8f0', ow=.035, sp=.04), T('애니카랜드 금호점', 'g7', '#43464e', .64, .55, .27, .36), T('자동차 수리', 'g7', '#43464e', .885, .55, .17, .36)], [('r', '#e9e9e4', .4, .2, 1, .86), ('r', '#83858b', .787, .36, .7895, .74)]),
 'anycar2': (560, 66, None, [T('자동차정비', 'g8', '#c9cac8', .57, .5, .36, .7, ol='#77797a', ow=.03, sp=.12), T('OVER REV', 'fib', '#c8433c', .88, .34, .18, .3, sl=.18), T('수입 · 국산', 'g8', '#3a3b3f', .88, .7, .17, .25)], [('r', '#3a3533', 0, .4, .78, .64), ('r', '#eeeee9', .785, .08, .985, .92), ('b', '#b9b9b2', .785, .08, .985, .92, .04, .1)] + [z for i in range(5) for z in (('e', '#8d9094', .05 + i * .072, .5, .36), ('e', '#26282b', .05 + i * .072, .5, .3), ('e', '#a9adb1', .05 + i * .072, .5, .13))]),
 'anycarv': (76, 330, '#2a2726', [T('자동차수리전문점', 'g9', '#c8323b', .5, .5, .74, .95, v=1, ol='#f0dedd', ow=.06)], []),
 'engineoil': (84, 330, '#eff1ee', [T('엔진오일교환시', 'g9', '#1f5f80', .72, .5, .36, .92, v=1), T('잔유찌꺼기', 'g9', '#a72f2c', .28, .36, .36, .62, v=1), T('100%', 'g9', '#a72f2c', .28, .73, .4, .06), T('제거', 'g9', '#a72f2c', .28, .87, .36, .18, v=1)], []),
 'maroni': (640, 330, '#eceeed', [T('MARONI', 'mo5', '#8d9092', .5, .4, .74, .17, sp=.2), T('kids & living select shop', 'mo3', '#8d9092', .5, .62, .64, .085, sp=.03, bold=.004)], []),
 'gs25': (520, 90, None, [T('GS', 'fib', '#eef1f2', .43, .5, .17, .62), T('25', 'fib', '#9ec9e2', .6, .5, .15, .62)], [('r', '#2b2a2c', 0, .16, 1, .84), ('r', '#5fb0cc', .02, .34, .29, .54), ('r', '#dfe9ec', .02, .58, .29, .63), ('r', '#5fb0cc', .71, .34, .98, .54), ('r', '#dfe9ec', .71, .58, .98, .63)]),
 'kairos': (76, 330, '#f3f3f5', [T('CAFE', 'mo5', '#4c4e54', .5, .1, .62, .042), T('카이로스', 'mj', '#4c4e54', .5, .55, .46, .62, v=1, sp=.35, bold=.004)], []),
 'speech': (640, 84, None, [G9('연세', '#eff0ee', .13, .19, '#6f7072'), G9('드림', '#c9402f', .33, .19, '#e6b7ab'), G9('언어발달센터', '#eff0ee', .71, .56, '#6f7072')], [('r', '#4a4644', .02, .3, .99, .7)]),
 'midam': (360, 74, None, [T('미담디자인', 'g8', '#f4f4f3', .5, .5, .94, .86, bold=.01)], []),
 'pharm': (500, 92, None, [G9('맑은샘약국', '#e8e6e6', .61, .74, '#8d8a8c', .8, sp=.06)], [('r', '#7f7a7c', .04, .4, .97, .66), ('r', '#f0f2ee', .065, .06, .155, .94), ('r', '#f0f2ee', .03, .29, .19, .71), ('r', '#4f9d6b', .08, .14, .14, .86), ('r', '#4f9d6b', .045, .37, .175, .63)]),
 'clinic': (670, 86, None, [G9('연세', '#ecebe4', .1, .15, '#77756f'), G9('드림', '#c9402f', .26, .15, '#e6b7ab'), G9('소아청소년과의원', '#ecebe4', .665, .63, '#77756f')], [('r', '#57524f', .01, .32, .99, .7)]),
 'meatv': (76, 420, None, [T('숯불 구이 전문점', 'yeon', '#d9cf33', .5, .5, .66, .96, v=1, sp=.18, ol='#7d7420', ow=.02, bold=.004)], []),
 'meat': (560, 84, '#2a2223', [T('숯불구이', 'yeon', '#e8c9c4', .11, .5, .16, .34), T('숯불구이', 'dok', '#cf2b38', .5, .5, .46, .84, bold=.02, ol='#7a1219', ow=.02), T('전문점', 'g8', '#2b2b2e', .87, .5, .12, .3)], [('r', '#9c2430', .02, .22, .2, .78), ('r', '#eeeae4', .78, .2, .96, .8)]),
 'refill': (520, 66, '#f0f0ec', [T('무한리필', 'g9', '#26407a', .25, .48, .34, .62), T('1인 18,000원', 'g9', '#26407a', .75, .48, .42, .58)], [('r', '#c43a2e', 0, .92, 1, 1)]),
 'jl': (380, 74, None, [T('제이엘', 'yeon', '#eceaf0', .27, .5, .48, .86, ol='#5e6480', ow=.03, bold=.012), T('피아노', 'yeon', '#c4474c', .77, .5, .44, .86, ol='#5a2530', ow=.03, bold=.012)], []),
 'jhair': (400, 76, '#2c2f45', [T('J 헤어', 'g8', W, .5, .5, .46, .6)], []),
 'xi': (300, 190, None, [T('Xi', 'mo6', '#454a60', .5, .5, .7, .86, bold=.02)], []),
 'xicenter': (420, 70, None, [T('Xi an Center', 'mo5', '#5d626e', .5, .5, .88, .66)], []),
 'xigate': (190, 96, None, [T('Xi', 'mo6', '#f1f2f4', .5, .5, .7, .86, bold=.02)], []),
 'xigate2': (560, 96, None, [T('금호센트럴자이', 'g9', '#f1f2f4', .5, .5, .96, .78, sp=-.03, sl=.04)], []),
 'kids': (560, 76, '#f3f1ea', [T('구립금호자이미소어린이집', 'jua', '#3f8a5a', .5, .5, .9, .6)], []),
 'pinout': (620, 70, '#26272a', [T('out', 'nu', '#c9a978', .2, .47, .07, .34), T('P', 'fi', '#e4e2dc', .5, .5, .024, .42), T('in', 'nu', '#c9a978', .775, .47, .04, .42)], [('e', '#e2e0da', .13, .5, .17), ('r', '#a7433c', .119, .46, .141, .54), ('b', '#e4e2dc', .474, .18, .526, .82, .05, .05), ('e', '#e2e0da', .825, .5, .17), ('p', '#4d5560', [(.825, .39), (.814, .58), (.836, .58)])]),
 'pinout2': (620, 70, '#3b3d42', [T('out', 'nu', '#d8a93c', .29, .5, .08, .5), T('in', 'nu', '#d8a93c', .72, .46, .045, .6)], [('e', '#ece9e4', .215, .5, .3), ('e', '#b8463f', .215, .5, .24), ('r', '#ece9e4', .2, .43, .23, .57), ('e', '#ece9e4', .775, .5, .3), ('e', '#33404d', .775, .5, .23), ('p', '#ece9e4', [(.775, .32), (.758, .62), (.792, .62)])]),
 'hrp': (640, 70, None, [T('OUT', 'fi', '#f2f2ef', .125, .54, .085, .5), T('P', 'fib', '#f2f2ef', .43, .5, .036, .8), T('IN', 'fi', '#f2f2ef', .685, .5, .05, .56), T('제한높이 2.3m', 'g8', '#f2f2ef', .885, .53, .2, .36)], [('e', '#f2f2ef', .045, .54, .28), ('e', '#b8463f', .045, .54, .22), ('r', '#f2f2ef', .031, .48, .059, .6), ('e', '#f2f2ef', .745, .5, .34), ('e', '#3f9a8c', .745, .5, .29), ('p', '#f2f2ef', [(.745, .27), (.727, .52), (.74, .52), (.74, .73), (.75, .73), (.75, .52), (.763, .52)])]),
 'hrgate': (420, 60, '#3f8a78', [T('래미안하이리버 아파트', 'g7', W, .5, .5, .86, .56)], []),
 'hrsign': (300, 90, '#5c3b48', [T('하이리버', 'g8', W, .43, .5, .64, .5)], [('l', W, .07, [(.8, .5), (.92, .5)]), ('l', W, .07, [(.875, .34), (.925, .5), (.875, .66)])]),
 # ── 금호2·3가동 주민센터(성동고딕) ── jmlogoa·jmkiosk = 성동구 로고(주인이 준 그림 img/seongdong_logo.png), jmlogoc = 빈 자리(편집기에서 넣는다)
 'jmroof': (640, 74, None, [T('금호2·3가동 주민센터', 'sd', '#f4f4f2', .5, .5, .97, .84, ol='#b9b7b4', ow=.02, sh='#2a1d1a')], []),
 'jmgate': (640, 124, '#8f8c95', [T('금호2·3가동 주민센터', 'sd', '#f6f6f4', .59, .52, .74, .5, sh='#3a3a44')], [('r', '#7d7a84', .33, 0, .332, 1), ('r', '#7d7a84', .66, 0, .662, 1), ('r', '#26407f', .2, .42, 1, .7)] + [z for i, c in enumerate(('#7a5a5c', '#e8c069', '#c98a63', '#f0dca6', '#8f8c95')) for z in (('e', c, .125, .7, .5 - i * .09),)] + [('r', '#8f8c95', 0, .7, .26, 1)]),
 'jmkiosk': (360, 60, '#cfcdd0', [T('무인민원발급창구', 'sd7', '#2f3272', .62, .52, .68, .56), T('성동구', 'sd7', '#4a4a86', .15, .79, .1, .2)], [('b', '#a5a3a8', .005, .03, .995, .97, .04, .02), ('i', 'seongdong_logo.png', .06, .1, .24, .66)]),
 'jmbook': (520, 76, '#eeece2', [T('작은', 'pen', '#3c4066', .13, .4, .1, .4), T('책마루', 'pen', '#2f2f78', .64, .52, .52, .8, sp=.45, bold=.03)], [('r', '#9ba0a2', .247, 0, .253, 1), ('r', '#9ba0a2', .497, 0, .503, 1), ('r', '#9ba0a2', .747, 0, .753, 1), ('b', '#9ba0a2', 0, 0, 1, 1, .05, 0)]),
 'jmvisit': (200, 100, None, [T('찾아가는', 'sd', '#33363a', .5, .26, .72, .3), T('동주민센터', 'sd', '#33363a', .5, .7, .94, .38)], []),
 'jmbanner': (92, 400, '#5145a0', [T('고유가', 'sd', '#f3e04a', .5, .2, .84, .06), T('피해', 'sd', '#f3e04a', .5, .275, .56, .06), T('지원금', 'sd', '#f3e04a', .5, .35, .84, .06), T('신청하세요', 'sd7', '#f4f3fa', .5, .43, .66, .025), T('접수 안내', 'sd7', '#5145a0', .5, .6, .5, .024)], [('b', '#f4f3fa', .1, .565, .9, .85, .03, .015), ('r', '#f4f3fa', .1, .57, .9, .84)] + [('r', '#8f88c4', .2, .65 + i * .032, .8 - (i % 3) * .1, .656 + i * .032) for i in range(6)] + [('e', '#f0a37a', .5, .94, .035)]),
 'jmheight': (420, 74, '#f1f1ee', [T('통행 높이 제한', 'g9', '#1c1c1f', .5, .52, .6, .56), T('2.2M', 'g8', '#1c1c1f', .09, .5, .1, .24), T('2.2M', 'g8', '#1c1c1f', .91, .5, .1, .24)], [z for x in (.09, .91) for z in (('e', '#c03a34', x, .5, .42), ('e', '#f1f1ee', x, .5, .35), ('p', '#1c1c1f', [(x - .02, .2), (x + .02, .2), (x, .31)]), ('p', '#1c1c1f', [(x - .02, .8), (x + .02, .8), (x, .69)]))]),
 'jmexit': (70, 180, '#23308c', [T('출차주의', 'g9', '#f4f5f8', .5, .5, .5, .84, v=1, sp=.1)], [('b', '#d5d8da', 0, 0, 1, 1, .03, 0)]),
 'jmlogoa': (120, 94, None, [], [('i', 'seongdong_logo.png', .01, .01, .99, .99)]), 'jmlogoc': (100, 90, None, [], []),
 'park': (460, 90, '#5b3d2a', [T('금옥소공원', 'jua', '#f4efdc', .5, .5, .7, .62)], []),
}
def draw(k, k2=1.5, q=2):
    w, h, bg, tx, sp = S[k]; w2, h2 = int(w * k2), int(h * k2); im = Image.new('RGBA', (w2 * q, h2 * q), (*hx(bg), 255) if bg else (0, 0, 0, 0))
    for z in sp: shape(im, z)
    for t in tx: put(im, t)
    pre = im.convert('RGBa').resize((w2, h2), Image.BOX); im = pre.convert('RGBA')
    if bg: return im
    a = im.getchannel('A'); g = pre
    for r in (1.5, 5): g = pre.filter(ImageFilter.GaussianBlur(r)); g.paste(pre, (0, 0), a.point(lambda v: 255 if v > 250 else 0)); pre = g
    out = g.convert('RGBA'); out.putalpha(a); return out  # 투명한 가장자리 색을 글자색으로 번지게 해 검은 테가 비치지 않게 한다
def shop_atlas(D=1024, k2=1.5):
    """간판을 1024px 그림 여러 장(shopsign0, shopsign1 …)에 나눠 담는다. 돌려주는 값: ([그림], {이름: (그림 번호, x, y, 폭, 높이 px)})"""
    pages, cell, free = [], {}, []                       # free: 빈 네모 (장, x, y, 폭, 높이) — 가장 꼭 맞는 자리부터 채운다
    for k, (w, h, *_) in sorted(S.items(), key=lambda t: (-t[1][0] * t[1][1], t[0])):
        w2, h2 = int(w * k2), int(h * k2); W2, H2 = w2 + 6, h2 + 6; fit = [f for f in free if f[3] >= W2 and f[4] >= H2]
        if not fit: pages.append(Image.new('RGBA', (D, D), (0, 0, 0, 0))); f = (len(pages) - 1, 4, 4, D - 4, D - 4); free.append(f); fit = [f]
        f = min(fit, key=lambda f: (min(f[3] - W2, f[4] - H2), f)); free.remove(f); p, x, y, a, b = f
        if a - W2 < b - H2: free += [(p, x + W2, y, a - W2, H2), (p, x, y + H2, a, b - H2)]
        else: free += [(p, x + W2, y, a - W2, b), (p, x, y + H2, W2, b - H2)]
        pages[p].paste(draw(k, k2), (x, y)); cell[k] = (p, x, y, w2, h2)
    return pages, cell
if __name__ == '__main__':
    p, _ = shop_atlas(); R = Image.new('RGB', (2060, 1030 * ((len(p) + 1) // 2)), '#8a8178')
    for n, i in enumerate(p): R.paste(i, (n % 2 * 1030, n // 2 * 1030), i)
    R.save('/home/claude/w/signs2.jpg'); print(len(p))

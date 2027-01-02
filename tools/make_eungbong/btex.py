# 무늬와 간판. 상호·색은 카카오 로드뷰(2026.07)대로, 글자는 비슷한 공개 글꼴. 전화번호·상표 그림은 넣지 않는다 — eungbong_sign_editor.html에서 이미지로 바꾼다
import os, io, sys, random, importlib.util
import numpy as np
from PIL import Image, ImageDraw
H_ = os.path.dirname(os.path.abspath(__file__))
def _mod(n, p): s = importlib.util.spec_from_file_location(n, os.path.join(H_, p)); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
T5 = _mod('sm_btex', '../make_samsung/btex.py'); FC = _mod('fac', '../make_real/fac.py')
b, N, noise, blocks, hx = T5.b, T5.N, T5.noise, T5.blocks, T5.hx
G = lambda t, bg, fg, w=.8, f='g8', W_=900, H=180, **k: (W_, H, bg, [N(t, fg, w, f, **k)], [])
V = lambda t, bg, fg, f='g9': (200, 220 * len(t), bg, [N(c, fg, .74, f, cy=(i + .5) / len(t)) for i, c in enumerate(t)], [])
R_ = lambda c, *a: ('r', c, *a)
DN = (1, 2, 3, 5, 6, 7, 8, 9, 10, 11)
b.SIGNS = {
 # 대림1차
 'dlogo': (420, 200, None, [N('대림', '#f2f3f3', .8, 'g9', sp=.12)], []), **{'dn%d' % k: (260, 260, None, [N(str(k), '#f2f3f3', .5 if k < 10 else .8, 'mo6')], []) for k in DN}, 'dgate': (1200, 180, None, [N('대림아파트', '#c9a24a', .7, 'g8', sp=.1)], []), 'dwel': (1100, 170, '#3b4a63', [N('대림1차아파트', '#f0f2f4', .8, 'g8')], []),
 # 서울대림아파트 상가(아이온수영장)
 'aion': (1400, 300, '#f3f6f8', [N('아이온수영장', '#1f6fc0', .62, 'g9', .6, .46, sp=.04), N('성동점', '#35a0d8', .18, 'g8', .6, .84)], [('e', '#35a0d8', .13, .5, .36), ('e', '#f3f6f8', .13, .42, .22), ('e', '#1f6fc0', .13, .62, .14)]), 'aionv': V('아이온수영장', '#1f6fc0', '#f6fafc'),
 'pt': (1400, 170, '#3f4750', [N('퍼스널트레이닝', '#f4f6f8', .74, 'g9', .57)], [('b', '#4fa0e0', .05, .2, .15, .8, .05, .1)]), 'dept': G('대림종합상가', None, '#3f6fb0', .92, 'g9', sp=.16), 'mug': (1200, 420, '#2c3e52', [N('무릎 시원', '#f2f6f8', .8, 'g9', cy=.3), N('정형외과', '#9fd0ea', .62, 'g8', cy=.72)], []), 
 # 로드뷰에서 읽은 서울대림아파트 상가 간판
 'bosu': G('대림종합보수', '#e9ebea', '#c8322c', .9, 'g9'), 'ari': G('아리음악학원', '#eceeec', '#d8622a', .84, 'g9'), 'fun': G('펀헤어', '#f4f3ee', '#26221f', .6, 'g9'), 'upo': (900, 180, '#f6f4f2', [N('우편취급국', '#d8342e', .7, 'g9', .56)], [('p', '#d8342e', [(.06, .3), (.17, .3), (.11, .7)])]), 'dang': (900, 300, '#2f3f8a', [N('당근국어', '#f07a3a', .84, 'g9', sh='#f6f0ea')], []),
 'saehwa': G('새화 인테리어', '#eceeec', '#2f4fa8', .88, 'g9'), 'hamo': G('하모니아트', '#eceeec', '#2f9aa8', .84, 'jua'), 'yejeon': (1200, 200, '#eceeec', [N('예전', '#2f4fa8', .26, 'g9', .24), N('인테리어', '#c8323a', .5, 'g9', .67)], []), 'engcafe': (1100, 200, '#3a3f8a', [N('영어카페', '#f2c02e', .6, 'dh', .6)], [('e', '#f2c02e', .14, .5, .3), ('e', '#3a3f8a', .14, .5, .18)]), 'dosu': (420, 380, '#26407a', [N('도수치료', '#eef2f8', .76, 'g9', cy=.74)], [('b', '#9fc4ec', .24, .2, .46, .5, .05, .1), ('b', '#9fc4ec', .54, .2, .76, .5, .05, .1)]), 'suaek': (420, 380, '#26407a', [N('영양수액', '#eef2f8', .76, 'g9', cy=.74)], [('b', '#9fc4ec', .24, .2, .46, .5, .05, .1), ('b', '#9fc4ec', .54, .2, .76, .5, .05, .1)]), 'danyang': G('단양떡방', '#e9e6e0', '#26221f', .7, 'mjb'), 'eden': G('에덴모터스', '#2f5fb0', '#f4f6fa', .84, 'g9'), 'yepunm': G('마녀집', '#2a2422', '#f0e6d8', .5, 'yeon'),
 # 빈 자리(글씨를 읽지 못한 간판)
 'x_y': (1200, 180, '#f2c33a', [N(' ', '#f2c33a', .1, 'g8')], []), 'x_w': (1200, 180, '#ebecea', [N(' ', '#ebecea', .1, 'g8')], []), 'x_b': (1200, 180, '#2f5fb0', [N(' ', '#2f5fb0', .1, 'g8')], []), 'x_k': (1400, 180, '#3a322c', [N(' ', '#3a322c', .1, 'g8')], []), 'x_g': (1200, 180, '#dfe6e0', [N(' ', '#dfe6e0', .1, 'g8')], []), 'x_r': (260, 900, '#c8323a', [N(' ', '#c8323a', .1, 'g8')], []), 
 # 주민센터
 'jumin': (1000, 150, None, [N('응봉동 주민센터', '#33383c', .92, 'g9', sp=.06)], []), 'juminv': (420, 560, '#7a2a4a', [N('응봉동', '#f6eef2', .7, 'g9', cy=.3), N('주민센터', '#f6eef2', .84, 'g9', cy=.62)], []),
 # 노선상가(북 → 남)
 'n_auto': (1600, 260, '#d9d2d2', [N('오토피스', '#3a3336', .4, 'mjb', .42, .46, sp=.06), N('수입자동차부품전문', '#3a3336', .26, 'g8', .82, .5)], [('e', '#3a3336', .09, .5, .34), ('e', '#d9d2d2', .1, .44, .26)]), 'n_kyo': (1400, 150, '#3a3633', [N('KYOCHON 1991', '#eae6dc', .7, 'mo6', sp=.1)], []), 
 # 파리바게뜨 상가
 'pb': (1400, 150, '#2c2f33', [N('PARIS BAGUETTE', '#eef0f2', .86, 'mo5', sp=.16)], []), 'pbaw': (1000, 90, '#1f2f63', [N('PARIS BAGUETTE', '#e9edf6', .5, 'mo5', sp=.1)], []), 'med': (900, 260, '#e9f0ea', [N('MEDIPHARM', '#2f5fb0', .88, 'mo6', cy=.36), N('메디팜현대약국', '#2f8a5a', .8, 'g9', cy=.76)], []), 'yak': (300, 300, '#d8342e', [N('약', '#fbf6f2', .7, 'g9')], []), 'fam': (1200, 260, '#26365f', [N('가정의학과', '#f4c84a', .62, 'g9', .55, .42), N('의원', '#f4f6fa', .14, 'g8', .93, .42), N('내과 · 소아청소년과', '#dfe6f2', .6, 'g7', .5, .8)], []), 'sohn': (1400, 300, '#2a2826', [N('손한의원', '#f0c98a', .62, 'mjb', .5, .5, sp=.2, bold=.02)], []), 'stco': (1400, 220, '#dfe3e6', [N('스터디', '#33383e', .36, 'g9', .28, .5, sp=.06), N('코어', '#33383e', .2, 'g7', .86, .5)], [('e', '#e0485a', .58, .5, .34), ('e', '#dfe3e6', .58, .5, .19), ('e', '#e0485a', .67, .5, .34), ('e', '#dfe3e6', .67, .5, .19)]), 'subj': (1500, 200, '#eef0f0', [N('과학   영어   수학', '#33383e', .8, 'g9')], [('b', '#33383e', x, .1, x + .24, .9, .02, .06) for x in (.1, .38, .66)]), 'yongin': (1500, 160, None, [N('용인대 경우태권도', '#f0603a', .94, 'dh', sp=.04, ol='#3a4a8a', ow=.03)], []), 'eng': (700, 230, '#f3f2ee', [N('영어·수학', '#2f56a4', .7, 'g9')], []),
 # 주택가 가게
 'cu': (900, 150, '#5f2a8a', [N('CU', '#b9d84a', .2, 'mo6')], [R_('#9ac83a', 0, 0, 1, .12)]), 'merry': (700, 130, '#3a2c26', [N('메리베이', '#f0e2cc', .7, 'yeon')], []), 'hair': (760, 170, '#f2efe8', [N('손소영헤어숍', '#4a3a42', .84, 'g8')], []), 'meori': V('머리나라', '#f4f1ea', '#26221f', 'mjb'), 'engm': (1500, 200, '#2f4a8a', [N('영어 · 수학전문학원', '#f2f5fa', .76, 'g9', .5), N('초등관', '#dfe6f4', .1, 'g8', .94)], []), 'cha': (1500, 260, '#f2c82e', [N('차수학', '#26221a', .32, 'g9', .27, .5), N('스마트캠퍼스', '#3a3420', .3, 'g8', .68, .32), N('우리학원', '#3a3420', .2, 'g8', .68, .72)], [R_('#26221a', .02, .2, .09, .8)]), 'misul': (1100, 200, '#f0ece6', [N('미술교습소', '#6a5a52', .6, 'yeon', cy=.4), N('ART STUDIO', '#8a7a70', .36, 'mo5', cy=.8)], []), 'car3': (420, 760, '#f4f4f2', [N('현대', '#2f3f8a', .5, 'g9', cy=.14), N('3급', '#d8342e', .66, 'g9', cy=.42), N('정비', '#2f3f8a', .6, 'g9', cy=.74)], []), 'engb': (700, 160, None, [N('응봉빌라트', '#5a4a3a', .9, 'g8')], []), 
 # 응봉교 동쪽
 'snack': (1300, 260, '#f0cc1e', [N('간식', '#2f7a3a', .26, 'dh', .27, .42, sp=.1), N('창고', '#2f7a3a', .26, 'dh', .76, .42, sp=.1), N('24시 무인점', '#f4f8ee', .17, 'g8', .17, .85), N('응봉점', '#f4f8ee', .12, 'g8', .86, .85)], [('b', '#9fc8dc', .46, .12, .58, .72, .1, 0), ('b', '#2f7a3a', .07, .74, .27, .96, .2, 0), ('b', '#2f7a3a', .78, .74, .94, .96, .2, 0)]), 'jeom': (700, 220, '#f2cf1e', [N('국대점핑', '#d8342e', .86, 'dh')], []), 'chuk': (800, 200, '#26241f', [N('축산백화점', '#f4f0e6', .8, 'yeon')], []), 'cue': (900, 200, '#4a2a78', [N('CU', '#b9d84a', .24, 'mo6')], [R_('#9ac83a', 0, .84, 1, 1)]), 'simjae': V('심재', None, '#e9e2d4', 'mjb'), 'bhc': (800, 200, '#e0a81e', [N('BHC 치킨', '#26201a', .76, 'mo6')], []), 'mania': (900, 200, '#b8322a', [N('치킨매니아', '#fbf2e4', .8, 'jua')], []), 'gs': (900, 190, '#2f86c8', [N('GS25', '#f6fafc', .4, 'mo6')], [R_('#57c4c0', 0, 0, 1, .16)]), 'gsv': (240, 700, '#4f46b8', [N('GS', '#f6f8fc', .7, 'mo6', cy=.3), N('25', '#8fe0e0', .7, 'mo6', cy=.56)], []), 'apm': (900, 200, '#2b3442', [N('AP모터스', '#f2f4f6', .7, 'g9')], []),
 # 학교
 'ghms': (1000, 160, None, [N('광희중학교', '#f3ead2', .9, 'g9', sp=.16)], []), 'ghgate': V('광희중학교', '#3a3530', '#efe6cc', 'mjb'), 'ebs': (1000, 160, None, [N('서울응봉초등학교', '#f2eee2', .96, 'g9', sp=.08)], []), 'ebgate': V('서울응봉초등학교', '#3d3a36', '#efe9d8', 'mjb'), 'ebban': (1600, 130, '#dfe5ea', [N('행복한 꿈을 키우는 응봉 어린이', '#35507a', .84, 'g8')], []), 'ebban2': (1600, 190, '#efe9d2', [N('응봉 어린이, 세상의 중심으로', '#4a6a3a', .8, 'yeon', bold=.02)], []), 'mark': (300, 300, None, [N('응봉', '#f4f6fa', .44, 'g9')], [('e', '#2f5f9a', .5, .5, .48)]), 'saem': (760, 200, '#3f7a4a', [N('응봉새말어린이공원', '#f4f6ea', .92, 'g9')], []),
}
b.SIGN2 = {}; b.FIXED = {'dlogo', *('dn%d' % k for k in DN), 'mark', 'pbaw', 'saem'}; SHOPC = b.SHOPC
NAME = {'aion': '아이온수영장 성동점', 'aionv': '아이온수영장(세로)', 'pt': '퍼스널트레이닝', 'mug': '정형외과', 'juminv': '응봉동 주민센터(안내판)', 'n_auto': '오토피스', 'n_kyo': '교촌치킨', 'pb': '파리바게뜨', 'med': '메디팜현대약국', 'fam': '가정의학과', 'stco': '스터디코어', 'cu': 'CU(응봉초 앞)', 'cue': 'CU(응봉교 동쪽)', 'meori': '머리나라', 'engm': '영어·수학전문학원', 'cha': '차수학', 'car3': '현대 3급정비', 'snack': '간식창고', 'ghgate': '광희중학교(문패)', 'ebgate': '서울응봉초등학교(문패)', 'ebban': '응봉초 현수막 위', 'ebban2': '응봉초 현수막 아래', 'dwel': '대림1차아파트(정문)', 'gsv': 'GS25(입간판)', 'x_y': '빈 자리(노랑)', 'x_w': '빈 자리(흰색)', 'x_b': '빈 자리(파랑)', 'x_k': '빈 자리(밤색)', 'x_g': '빈 자리(연초록)', 'x_r': '빈 자리(빨강 세로)', 'yejeon': '예전 인테리어', 'dosu': '도수치료(창)', 'suaek': '영양수액(창)', 'simjae': '심재(카페)'}
sname = lambda k: NAME.get(k) or (b.SIGNS[k][3][0][0] if b.SIGNS[k][3] and isinstance(b.SIGNS[k][3][0][0], str) and len(b.SIGNS[k][3][0][0]) > 1 else ''.join(n[0] for n in b.SIGNS[k][3] if isinstance(n[0], str)))
F = 2.8; GT = '#6f9f9c'
def sheet(w, fn, c, rows=4, seed=0, lo=2.4, hi=2, st=2.4, h=F):      # 층마다 다른 그림 rows개를 쌓은 한 장
    I = []
    for j in range(rows): p = FC.Pn(w, h, c, seed * 31 + j); fn(p, j); I.append(p.done(lo, hi, st))
    M = Image.new('RGB', (I[0].width, I[0].height * rows)); [M.paste(i, (0, k * i.height)) for k, i in enumerate(I)]; return M, [w, h * rows]
def textures():
    o, cell = T5.textures(); T = {}; WH, LG, BG, CH = '#e3e5e5', '#cfd2d3', '#d0c4ad', '#5b5f66'; fr = '#eef0ee'
    band = lambda p, c=WH: (p.R(0, 0, p.w, .1, FC.mul(c, .74)), p.R(0, p.h - .34, p.w, p.h, c), p.R(0, p.h - .36, p.w, p.h - .33, FC.mul(c, .7)))
    def bal(p, j):                                       # 거실 앞 창: 흰 난간벽 + 넓은 유리 + 난간살
        band(p); p.win(.08, .16, p.w - .08, p.h - .38, 4, fr, GT, .04, None, False, None, [.9, 1.1, 1.1, .9]); p.rail(.06, p.w - .06, p.h - 1.25, p.h - .36, '#e9ebea', .13, .022)
    T['dl_bal'] = sheet(4.4, bal, LG, 4, 1); T['dl_bal2'] = sheet(4.4, bal, LG, 4, 7)
    def bw(p, j): band(p, FC.mul(BG, 1.02)); p.win(p.w / 2 - .85, .72, p.w / 2 + .85, 2.0, 2, fr, GT, .045)
    T['dl_win'] = sheet(3.0, bw, BG, 4, 2)
    def gw(p, j): p.R(0, 0, p.w, .04, FC.mul(LG, .8)); p.win(p.w / 2 - .5, .85, p.w / 2 + .5, 1.75, 2, fr, GT, .04); p.louv(.18, 1.1, .6, 1.7, '#8a8e90') if j % 2 else None
    T['dl_wg'] = sheet(2.6, gw, LG, 4, 3)
    def cor(p, j):                                       # 복도: 위는 그늘진 복도 안(현관문·창), 아래는 회색 난간벽
        p.R(0, 0, p.w, p.h, '#3b3f43'); p.R(0, .0, p.w, .12, '#2b2e31'); q = p.q
        for i in range(2): x = .5 + i * 3.3; p.R(x, .25, x + .95, 1.75, FC.mul(q.choice(['#4a5a63', '#4d5d66', '#52606a']), .9)); p.R(x + .8, 1.0, x + .86, 1.1, '#a9adaf'); p.win(x + 1.35, .5, x + 2.5, 1.4, 2, '#9fa3a4', '#5d7476', .04, None, False)
        p.R(p.w - .3, 0, p.w, p.h, '#8d9194'); c = '#b9bcbf'; p.R(0, 1.55, p.w, p.h - .12, c); p.R(0, 1.55, p.w, 1.63, FC.mul(c, 1.1)); p.R(0, 1.63, p.w, 1.66, FC.mul(c, .7)); p.R(0, p.h - .12, p.w, p.h, FC.mul(c, .62)); [p.R(x, 1.66, x + .02, p.h - .12, FC.mul(c, .8)) for x in (1.65, 3.3, 4.95)]
    T['dl_cor'] = sheet(6.6, cor, '#b9bcbf', 4, 4)
    def dk(p, j): band(p, '#8f9398'); p.win(.15, .3, p.w - .15, 1.9, 4, '#d9dcdc', '#5f7f80', .04)
    T['dl_dk'] = sheet(3.4, dk, CH, 4, 5)
    def side(p, j): p.R(0, 0, p.w, .03, FC.mul(p.c, .84)); p.R(0, .03, p.w, .05, FC.mul(p.c, 1.06))
    T['dl_side'] = sheet(6, side, '#dcdedf', 4, 6, 3.4, 2, 4); T['dl_sideK'] = sheet(4, side, '#4b4f56', 4, 8, 3, 2, 3); T['dl_sideB'] = sheet(4, side, BG, 4, 9, 3, 2, 3)
    def stw(p, j): p.R(0, 0, p.w, .03, FC.mul(p.c, .84)); p.win(p.w / 2 - .45, .9, p.w / 2 + .45, 1.7, 2, '#c9cccc', '#5f7f80', .04)
    T['dl_st'] = sheet(2.8, stw, '#c3c6c9', 4, 10)
    def gr(p, j): p.R(0, 0, p.w, p.h, '#33383a'); p.win(.2, .4, p.w - .2, 2.1, 4, '#a9adad', '#4a5a5a', .05, None, False, ['dark'] * 4); p.R(0, 2.2, p.w, p.h, '#a6663f' if j % 2 else '#9a5c38')
    T['dl_gr'] = sheet(4.4, gr, '#8a5a40', 1, 11)
    # 벽돌
    TC = ['#b4664a', '#ad5f44', '#bd7052', '#a8593f']; RB = ['#8a4636', '#934c3a', '#7f3f31', '#9a5440', '#86422f']; DB = ['#6d4034', '#75473a', '#643a2f', '#7d4c3c', '#5a352c']; MX = ['#b58d70', '#a47a60', '#c6a185', '#8f6a55', '#9a8272', '#bfa48c']; BK = ['#8f8272', '#a39684', '#7c6f61', '#b0a492', '#6e6257']
    sz = lambda im: im.resize((640, 640), Image.LANCZOS)
    T['ghb'] = sz(FC.brick(4, 4, TC, '#9a7a68', 11, .3, .1)), [4, 4]; T['ebb'] = sz(FC.brick(4, 4, ['#8f4a38', '#974f3c', '#863f30', '#9c5743'], '#8a7468', 12)), [4, 4]; T['hred'] = sz(FC.brick(4, 4, RB, '#a89a8e', 13)), [4, 4]; T['hdbr'] = sz(FC.brick(4, 4, DB, '#a0938a', 14)), [4, 4]; T['hmix'] = sz(FC.brick(4, 4, MX, '#8a7c70', 15, .24, .08)), [4, 4]; T['hold'] = sz(FC.brick(4, 4, BK, '#6a6058', 16)), [4, 4]; T['hora'] = sz(FC.brick(4, 4, ['#a8563c', '#b05f43', '#9c4f37'], '#b8a898', 17)), [4, 4]
    tl = lambda n, m, cs, mort, s, w, h: (noise(blocks(640, 640, n, m, mort, cs, 2, 0, 0), 3, s), [w, h])
    T['wtile'] = tl(16, 16, ['#e9eae8', '#eeefed', '#e3e5e3', '#f1f2f0'], '#b9bcba', 18, 3.2, 3.2); T['gytl'] = tl(20, 10, ['#a9b2bb', '#b1bac2', '#a1aab4', '#b7bfc6'], '#8b949d', 19, 2.4, 2.4); T['citl'] = tl(18, 9, ['#dcd6c8', '#e3ddd0', '#d5cebf'], '#b3ab9b', 20, 2.2, 2.2)
    p = FC.Pn(5, 5, '#dcdedd', 30); p.grooves(.28, 0, None, 0, None, .02, .82, 1.04); T['mpan'] = p.done(2, 1.4, 2).resize((420, 420), Image.LANCZOS), [5, 5]
    p = FC.Pn(3, 3, '#d78f35', 31); [p.R(x, 0, x + .05, 3, '#b87426') for x in np.arange(0, 3, .2)]; T['olouv'] = p.done(2, 1.4, 2).resize((300, 300), Image.LANCZOS), [3, 3]
    # 학교 창
    def sch(c, tint, fr_, n=4, two=True):
        p = FC.Pn(6.4, 2.1, c, 40 + n); p.win(.1, .08, 6.3, 2.0, n, fr_, tint, .05, .72 if two else None, False); return p.done(0, 1, 0).resize((620, 203), Image.LANCZOS), [6.4, 2.1]
    T['ws_b'] = sch('#6c7480', '#3f6fa8', '#c9ced3', 6); T['ws_w'] = sch('#d9dad6', '#5f8288', '#f0f2f0', 5); T['ws_g'] = sch('#59636a', '#56707c', '#aeb5b9', 4)
    p = FC.Pn(4, 6, '#9fb2be', 45); [p.glass(i * 1 + .04, j * 1 + .04, i + .96, j + .96, '#4f7488', 'plain') for i in range(4) for j in range(6)]; T['gtow'] = p.done(0, 1, 0).resize((340, 510), Image.LANCZOS), [4, 6]
    p = FC.Pn(4, 4, '#7d8790', 46); [(p.R(x, 0, x + .05, 4, '#98a2aa'), p.R(x + .05, 0, x + .08, 4, '#626b73')) for x in np.arange(0, 4, .45)]; T['mroof'] = p.done(4, 1.4, 4).resize((320, 320), Image.LANCZOS), [4, 4]
    p = FC.Pn(4, 4, '#5a6152', 47); [(p.R(x, 0, x + .05, 4, '#6c7363'), p.R(x + .05, 0, x + .08, 4, '#474d41')) for x in np.arange(0, 4, .5)]; T['oroof'] = p.done(5, 1.4, 5).resize((320, 320), Image.LANCZOS), [4, 4]
    p = FC.Pn(4, 4, '#5f93b8', 48); [(p.R(x, 0, x + .05, 4, '#7aabcd'), p.R(x + .05, 0, x + .08, 4, '#4a7898')) for x in np.arange(0, 4, .4)]; T['broof'] = p.done(4, 1.4, 4).resize((320, 320), Image.LANCZOS), [4, 4]
    p = FC.Pn(4, 4, '#3f8c68', 49); [(p.R(x, 0, x + .05, 4, '#55a37e'), p.R(x + .05, 0, x + .08, 4, '#2f7052')) for x in np.arange(0, 4, .5)]; T['gmroof'] = p.done(4, 1.4, 4).resize((320, 320), Image.LANCZOS), [4, 4]
    # 집 창: 은색·흰·짙은 틀, 방범창
    for nm, fr_, tint, grille in (('hwA', '#d9dcdc', '#5f7f84', 0), ('hwB', '#e9e8e2', '#6c8a86', 0), ('hwC', '#4a4038', '#566a6c', 0), ('hwG', '#cfd2d2', '#5a7478', 1), ('hwN', '#3f6a58', '#5f8a80', 0)):
        p = FC.Pn(2.1, 1.35, '#77706a', ord(nm[2])); p.win(.06, .05, 2.02, 1.28, 2, fr_, tint, .05, None, False)
        if grille: [p.R(x, .05, x + .025, 1.3, '#e3e4e2') for x in np.arange(.08, 2.1, .12)]; [p.R(0, y, 2.1, y + .03, '#e3e4e2') for y in (.35, .95)]
        T[nm] = p.done(0, 1.2, 0).resize((210, 135), Image.LANCZOS), [2.1, 1.35]
    p = FC.Pn(6.4, 1.9, '#6f7a80', 70); p.win(.05, .05, 6.35, 1.85, 6, '#aab0b4', '#3f8f84', .05, None, False, ['plain'] * 6); T['wgrn'] = p.done(0, 1, 0).resize((640, 190), Image.LANCZOS), [6.4, 1.9]
    p = FC.Pn(6.4, 1.9, '#5a6065', 71); p.win(.05, .05, 6.35, 1.85, 4, '#dfe2e2', '#6f93a6', .05, None, False); T['wlow'] = p.done(0, 1, 0).resize((640, 190), Image.LANCZOS), [6.4, 1.9]
    # 대림1차 옹벽: 회색 콘크리트 판(2m마다 세로 홈)과 그 위 구멍 벽돌담
    p = FC.Pn(6, 4, '#c3c7ca', 80); [(p.R(x, 0, x + .09, 4, '#6d7275'), p.R(x + .09, 0, x + .12, 4, '#dfe2e4')) for x in (0, 2, 4)]; T['cwl'] = p.done(7, 2, 9).resize((600, 400), Image.LANCZOS), [6, 4]
    a = Image.new('RGBA', (640, 320), (0, 0, 0, 0)); d = ImageDraw.Draw(a); q = random.Random(5); rb = ['#8a4434', '#94503e', '#7c3c2e', '#9c5845']      # 2.4m × 1.2m
    d.rectangle((0, 0, 640, 40), fill=hx('#9a4f3c') + (255,)); [d.line((x, 0, x, 40), fill=hx('#5e2f24') + (255,), width=3) for x in range(0, 640, 20)]
    for j in range(12):
        y = 40 + j * 23
        for i in range(-1, 11): x = i * 64 + (32 if j % 2 else 0); d.rectangle((x, y, x + 42, y + 20), fill=hx(q.choice(rb)) + (255,))
    d.rectangle((0, 306, 640, 320), fill=hx('#7c3c2e') + (255,)); T['latt'] = a, [2.4, 1.2]
    p = FC.Pn(4, 2.4, '#8a4434', 81); T['rbw'] = sz(FC.brick(4, 4, RB, '#a8988c', 82)), [4, 4]
    a = Image.new('RGBA', (512, 384), (0, 0, 0, 0)); d = ImageDraw.Draw(a)                         # 초록 방음벽: 아래 흡음판, 위 유리, 은색 기둥(4m × 3m)
    d.rectangle((0, 0, 512, 384), fill=(96, 150, 128, 255)); d.polygon([(0, 20), (200, 20), (20, 230), (0, 230)], fill=(132, 180, 158, 255)); d.rectangle((0, 240, 512, 384), fill=hx('#3f8a66') + (255,)); [d.line((0, y, 512, y), fill=hx('#2f7050') + (255,), width=3) for y in range(252, 384, 14)]; d.rectangle((0, 0, 512, 12), fill=hx('#9aa4a6') + (255,)); d.rectangle((0, 234, 512, 246), fill=hx('#9aa4a6') + (255,)); d.rectangle((0, 0, 22, 384), fill=hx('#a9b2b4') + (255,)); d.rectangle((22, 0, 28, 384), fill=hx('#6a7476') + (255,)); T['sbar'] = a.convert('RGB'), [4, 3]
    a = Image.new('RGBA', (512, 256), (0, 0, 0, 0)); d = ImageDraw.Draw(a)                         # 초록 철망 담(3m × 1.5m)
    [d.line((x, 0, x, 256), fill=hx('#3f8a52') + (255,), width=5) for x in range(0, 512, 26)]; [d.line((0, y, 512, y), fill=hx('#3f8a52') + (255,), width=5) for y in range(4, 256, 44)]; d.rectangle((0, 0, 14, 256), fill=hx('#2f7a44') + (255,)); T['gmesh'] = a, [3, 1.5]
    a = Image.new('RGBA', (512, 256), (0, 0, 0, 0)); d = ImageDraw.Draw(a)                         # 보도 난간: 검은 틀 + 노랑·검정 작은 판(2m × 1m)
    [d.rectangle((0, y, 512, y + 13), fill=hx('#2c3036') + (255,)) for y in (14, 78, 150, 206)]; [d.rectangle((x, 8, x + 16, 256), fill=hx('#2c3036') + (255,)) for x in (0, 496)]; [d.rectangle((x, y, x + 52, y + 46), fill=hx(c) + (255,)) for x, y, c in ((60, 96, '#f0a81e'), (190, 98, '#3a3f45'), (330, 160, '#f0a81e'), (420, 92, '#3a3f45'), (120, 164, '#3a3f45'))]; T['krail'] = a, [2, 1]
    a = Image.new('RGBA', (512, 256), (0, 0, 0, 0)); d = ImageDraw.Draw(a)                         # 접이식 교문(3m × 1.6m)
    [(d.line((x, 20, x + 64, 236), fill=hx('#c9ced2') + (255,), width=9), d.line((x + 64, 20, x, 236), fill=hx('#dfe3e6') + (255,), width=9)) for x in range(0, 512, 64)]; [d.rectangle((x - 5, 6, x + 5, 250), fill=hx('#eef1f3') + (255,)) for x in range(0, 520, 64)]; T['accg'] = a, [3, 1.6]
    a = Image.new('RGBA', (512, 256), (0, 0, 0, 0)); d = ImageDraw.Draw(a)                         # 고산자로 옆 흰 장식 울타리(3m × 1m)
    d.rectangle((0, 120, 512, 256), fill=hx('#c6cacc') + (255,)); [d.rectangle((x + 18, 140, x + 110, 236), fill=hx('#4a4f52') + (255,)) for x in range(0, 512, 128)]; [d.rectangle((x + 30 + i * 16, 140, x + 35 + i * 16, 236), fill=hx('#9a9fa2') + (255,)) for x in range(0, 512, 128) for i in range(5)]; [d.line((x, 30 + 14 * (i % 2), x, 124), fill=hx('#e6eaea') + (255,), width=5) for i, x in enumerate(range(6, 512, 20))]; [d.rectangle((0, y, 512, y + 6), fill=hx('#e6eaea') + (255,)) for y in (48, 100)]; T['wdeco'] = a, [3, 1.5]
    im = blocks(512, 512, 10, 6, '#8d8370', ['#b5a88c', '#bdb096', '#ada084', '#c2b59b'], 3, .5, 0); T['swst'] = noise(noise(im, 8, 83), 4, 84, 5), [4.2, 3.4]
    T['turf'] = T5_(o, 'courtg', '#3c6b45', '#427249'); T['tred'] = noise(Image.new('RGB', (256, 256), hx('#a8503e')), 6, 85), [5, 5]; T['bcourt'] = noise(Image.new('RGB', (256, 256), hx('#4a6f96')), 5, 86), [5, 5]
    for k, (im, s) in T.items(): u = io.BytesIO(); im.save(u, 'WEBP', quality=86, method=4, exact=True); o[k] = (u.getvalue(), s)
    return o, cell
def T5_(o, k, a, c): im = Image.new('RGB', (512, 512), hx(a)); d = ImageDraw.Draw(im); [d.rectangle((x, 0, x + 63, 512), fill=hx(c)) for x in range(0, 512, 128)]; return noise(im, 6, 86), [18, 18]
MASKS = (*T5.MASKS, 'latt', 'gmesh', 'krail', 'accg', 'wdeco')
if __name__ == '__main__':
    o, c = textures(); P = Image.new('RGB', (1800, 1500), (120, 124, 126)); x = y = 0; ks = list(o); ks = ks[ks.index('dl_bal'):]
    for k in ks:
        im = Image.open(io.BytesIO(o[k][0])).convert('RGBA'); im.thumbnail((170, 170)); P.paste(im, (x, y), im); ImageDraw.Draw(P).text((x, y), k, fill=(255, 0, 0)); x += 176
        if x > 1620: x, y = 0, y + 176
    y += 176; x = 0
    for k, v in c.items():
        if k in b.SIGNS:
            im = Image.open(io.BytesIO(o[v[0]][0])).convert('RGBA'); w, h = im.size; im = im.crop((int(v[1] * w), int(v[2] * h), int(v[3] * w), int(v[4] * h))); im.thumbnail((170, 74)); P.paste(im, (x, y), im); x += 176
            if x > 1620: x, y = 0, y + 76
    P.crop((0, 0, 1800, min(1500, y + 90))).save(sys.argv[1], quality=88)

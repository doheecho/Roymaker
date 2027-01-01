# 무늬와 간판. 상호·색은 거리뷰(2024.10~2026.09)대로, 글자는 비슷한 공개 글꼴. 전화번호·상표 그림·현수막은 넣지 않는다 — samsung_sign_editor.html에서 이미지로 바꾼다
import os, io, sys, random, importlib.util
import numpy as np
from PIL import Image, ImageDraw
H_ = os.path.dirname(os.path.abspath(__file__)); _s = importlib.util.spec_from_file_location('pr_btex', os.path.join(H_, '../make_prugio/btex.py')); T4 = importlib.util.module_from_spec(_s); _s.loader.exec_module(T4); T3 = T4.T3
b, N, TT, noise, blocks, hx, W, slats, vt, wins, tx = T3.b, T3.N, T3.TT, T3.noise, T3.blocks, T3.hx, T3.W, T3.slats, T3.vt, T3.wins, T3.tx
G = lambda t, bg, fg, w=.76, f='g8', W_=900, H=180: (W_, H, bg, [N(t, fg, w, f)], [])
V = lambda t, bg, fg, f='g8': (200, 220 * len(t), bg, [N(c, fg, .72, f, cy=(i + .5) / len(t)) for i, c in enumerate(t)], [])
T2_ = lambda a, b_, bg, fa, fb: (900, 240, bg, [N(a, fa, min(.86, len(a) * .125), 'g9', cy=.36), N(b_, fb, min(.8, len(b_) * .075), 'g7', cy=.8)], [])
APT = (101, 102, 103, 104, 201, 202, 203, 204, 301, 302, 303)
b.SIGNS = {
 # 단지
 'rm': (620, 190, None, [N('래미안', '#f2f5f7', .94, 'g8')], []), 'rmd': (620, 190, None, [N('래미안', '#3d4a57', .94, 'g8')], []), **{'n' + str(k): (420, 190, None, [N(str(k), '#f2f5f7', .8, 'mo6')], []) for k in APT}, **{'d' + str(k): (420, 190, None, [N(str(k), '#3d4a57', .8, 'mo6')], []) for k in APT},
 'gate': (1100, 200, None, [N('금호삼성래미안', '#2f4a63', .94, 'g8')], []), 'gatev': (230, 1000, '#f3f5f5', [N(c, '#2f5f7a', .5, 'g9', cy=(i + .8) / 7.6) for i, c in enumerate('금호삼성래미안')], []), 'hana': (700, 180, None, [N('하나아파트', '#c9a85a', .9, 'g8')], []), 'hanaw': (700, 180, None, [N('하나아파트', '#b0424a', .9, 'g8')], []),
 # 단지 상가
 'smart': G('삼성할인마트', '#e2553a', '#fdf6e0', .86, 'g9'), 'scyber': G('삼성싸이버', '#f4f2ec', '#b02a30', .8, 'g9'), 'scyber2': G('삼성싸이버부동산', '#f4f2ec', '#33363a', .92, 'g9'), 'sdan': G('단지내 래미안', '#f2c62e', '#2f56a4', .84, 'g9'), 'spiano': V('가온피아노', '#d8508a', '#fdf6fa', 'g9'), 'swash': V('삼성세탁', '#f1f4f8', '#2f6fc0', 'g9'), 'sint': G('수인테리어', '#e9eaea', '#33363a', .8),
 # 금호로 동쪽
 'imart': G('아이마트 안경·콘택트', '#a88a4a', '#fbf6e8', .94, 'g9'), 'imartv': V('안경', '#c8322c', '#fdf6ee', 'g9'), 'eng': T2_('영어', '수학', '#f3f3f0', '#c8322c', '#c8322c'), 'nick': G('Nick Daddy', '#f4f3ef', '#2a2a2c', .6, 'mo6'), 'sundae': G('함흥순대국', '#4a3038', '#f2c64a', .8, 'mjb'), 'will': G('We Will, COFFEE', '#7a2a30', '#f6efe4', .86, 'mo6'), 'pizza': G('PIZZA PASTA WINE', '#e9e2d0', '#5a4632', .9, 'mo5'), 'ssint': G('삼성인테리어', '#efe6da', '#5a2a30', .8, 'g9'),
 'ebada': (1200, 190, None, [N('에바다교회 기도원', '#4a3aa0', .96, 'g9')], []), 'homsys': G('HOMSYS', '#3f86c4', '#f6fafc', .7, 'mo6'), 'bedm': G('침대·온열매트', '#2f56b0', '#fbfbf6', .8, 'g9'), 'kint': G('STUDIO KINT', '#2f6a4a', '#e6eee0', .84, 'mo5'), 'wellee': G('WELLEE MARS', '#1e1e20', '#e6e2d8', .8, 'mo6'), 'siloam': (900, 190, None, [N('실로암교회', '#3f6fc0', .84, 'g9')], []),
 'tax': G('세무회계사무소', '#dfe2e4', '#3a4450', .86), 'hy': G('hy', '#f3f2ee', '#d8508a', .24, 'mo6'), 'tadis': G('태디스에스테틱', '#f1f1ef', '#4a4a4e', .84), 'bath': G('BATHPLAN', '#2e3338', '#eef0f0', .7, 'mo6'), 'bath2': G('대림바스플랜', '#22262a', '#eef0f0', .8), 'anook': G('ANOOK', '#f4f3f0', '#2a2a2c', .6, 'mo6'), 'jeil': G('제일학원', '#2a3350', '#eef1f6', .7, 'g9'), 'jeilb': V('제일학원', '#3a2f7a', '#f2f2fa', 'g9'),
 'tn': G('태능숯불갈비', '#3a2a24', '#f0c8c0', .86, 'mjb'), 'minam': G('미남손', '#3fa8b0', '#fbfdfd', .6, 'g9'), 'hanab': G('하나은행 365', '#1f8a78', '#fbfdfa', .8, 'g9'), 'cu': (900, 150, '#5f2a8a', [N('CU', '#b9d84a', .3, 'mo6', cx=.5)], [('r', '#9ac83a', 0, 0, 1, .12)]), 'nore': G('노래연습장', '#8a1f24', '#f6d9a0', .8, 'jua'), 'norev': V('노래방', '#8a1f24', '#f6d9a0', 'jua'),
 'gawi': G('가위손 HAIR SALON', '#2c2b2e', '#eceae6', .92, 'g9'), 'yogurt': G('요거트퍼플', '#6a3aa0', '#fbf6fe', .78, 'jua'), 'diana': G('키즈파티룸', '#e88ab4', '#fdf8fb', .78, 'jua'), 'phut': G('Pizza Hut', '#26262a', '#e8463a', .62, 'mo6'), 'jeil4': (240, 900, '#2f56b0', [N(c, '#fbfbf4', .62, 'g9', cy=(i + .55) / 4.1) for i, c in enumerate('임대문의')], []),
 'koki': G('코끼리당구장', '#8a8f9a', '#f2d64a', .84, 'jua'), 'blues': G('Smooth Blues BAR', '#d9dbe0', '#3a3f5a', .92, 'mo6'), 'dul': G('둘둘치킨', '#26242a', '#f0c24a', .7, 'jua'), 'gsw': G('금수원', '#c8202a', '#fdf4e4', .56, 'mjb'), 'bija': G('비자요가', '#1f2a2c', '#7ae0d8', .7, 'jua'), 'choco': G('쇼콜리디아', '#9fd4e0', '#3f6a80', .78, 'mjb'), 'yeoil': G('여일축산', '#f6f4f0', '#3a2a28', .7, 'g9'), 'manv': V('만화방', '#3f6fc0', '#fbfbf6', 'g9'),
 'domino': G("Domino's Pizza", '#2a4fa0', '#fbfbfa', .84, 'mo6'), 'study': (900, 190, None, [N('Study Mate', '#5a3a9a', .84, 'mo6')], []), 'hanwoo': G('만족오향족발', '#3a2a22', '#e9c88a', .8, 'mjb'),
 # 독서당로
 'nh': G('NH농협은행', '#2f8a4a', '#f6e04a', .7, 'g9'), 'jeilw': (1500, 150, '#2f4a86', [N('제일학원   제일학원   제일학원', '#f2f4fa', .94, 'g9')], []), 'jeilq': (1200, 150, '#2f4a86', [N('게으른 자 들어오지 말라!', '#f2f4fa', .9, 'mjb')], []), 'jeilv': (260, 900, '#2f4a86', [N('제일', '#f6f7fb', .84, 'g9', cy=.24), N('학원', '#f6f7fb', .84, 'g9', cy=.72)], []), 'yagu': (1200, 180, None, [N('성동야구아카데미', '#f6f2ec', .94, 'g9', sh='#5a3422')], []), 'mujin': G('무진주부뚜막', '#26242a', '#f2ece6', .8, 'mjb'), 'atel': G('아뜰리에옐로우', '#e9b93a', '#3a2c1c', .82),
 # 51길·55길
 'parco': (1500, 170, None, [N('PARCO   MUSUMAK', '#f4f2ec', .94, 'mo6')], []), 'bouil': G('AU BOUILLON', '#5a5652', '#ece8de', .8, 'mo5'), 'hamp': G('함평마을', '#26242a', '#e9c24a', .66, 'mjb'), 'noroo': G('노루페인트', '#3f9a5a', '#f8fbf0', .8, 'g9'), 'color': T2_('컴퓨터자동조색전문점', '방수공사 바닥공사', '#2f8a4a', '#fbfbe8', '#f6e98a'), 'gabal': V('가발상담', '#2f7fd0', '#fbfdfd', 'g9'), 'nassi': G('나나씽크공장', '#3f9a86', '#f2b24a', .8, 'jua'), 'jeju': V('나나씽크', '#eef0ee', '#3a4a8a', 'g9'), 'metal': G('금속제조', '#c9cccd', '#2f3f7a', .6, 'g9'), 'gswp': G('금수원 중화요리', '#e0507a', '#fdf4f6', .86, 'g9'),
 # 이름을 읽지 못한 가게에 두루 쓰는 간판
 'g1': G('세탁', '#3f7fc4', '#fbfbf6', .3, 'g9'), 'g2': G('미용실', '#d86a8a', '#fdf6f8', .46, 'jua'), 'g3': G('공인중개사', '#f1f3f4', '#2f56a4', .8, 'g9'), 'g4': G('분식', '#e8842e', '#fdf6e8', .32, 'jua'), 'g5': G('철물', '#4a5a4a', '#f4f1d8', .32, 'g9'), 'g6': G('식당', '#8a2a22', '#fbf0dc', .32, 'g9'), 'g7': G('슈퍼', '#2f8a5a', '#fbfbe8', .32, 'g9'), 'g8': G('커피', '#3a2a24', '#ead8bc', .32, 'mjb'), 'g9': G('목공', '#5a5f6a', '#f1f1ee', .32, 'g8'), 'g10': G('인쇄', '#2f3f6a', '#f3f3ee', .32, 'g8')}
# 개인 상호: 거리뷰 간판의 바탕·글자 배치·간단한 그림까지 맞춘다(전화번호는 뺌)
R_ = lambda c, *a: ('r', c, *a)
b.SIGNS.update({
 'imart': (1400, 190, '#b79a5c', [N('아이마트', '#f6f1e4', .25, 'g8', .36, .52, ol='#3a3234', ow=.06, sh='#3a3234'), N('안경·콘택트', '#f6f1e4', .36, 'g8', .69, .52, ol='#3a3234', ow=.06, sh='#3a3234')], [R_('#a5894c', x / 70, 0, x / 70 + .006, 1) for x in range(70)] + [('b', c, x, .2, x + .078, .8, w, .26) for c, w in (('#3a3234', .13), ('#f6f1e4', .085)) for x in (.045, .135)] + [('l', '#f6f1e4', .08, [(.12, .42), (.137, .42)])]),
 'imartv': V('안경', '#c8322c', '#fdf6ee', 'g9'),
 'eng': (300, 300, '#e9ecee', [N(c, '#e2383a', .29, 'g9', cx=x, cy=y) for c, x, y in (('영', .26, .28), ('어', .26, .74), ('수', .74, .28), ('학', .74, .74))], [R_('#3f4a4e', .485, 0, .515, 1)]),
 'hanui': (700, 130, None, [N('성광한의원', '#6a5fc0', .92, 'mjb', ol='#eeeefa', ow=.05)], []),
 'nick': (900, 170, None, [N('Nick Daddy', '#1e1e20', .9, 'mo5', bold=.012)], []),
 'sundae': (1100, 190, '#a8501e', [N('함흥순대국', '#f0b03a', .64, 'yeon', .58, .5, ol='#1e1614', ow=.1, bold=.03)], [R_('#c96a2a', 0, .3, 1, .42), ('e', '#d85a9a', .1, .5, .46), ('e', '#f4e8ee', .1, .5, .36), ('e', '#3a2c30', .1, .55, .26), ('e', '#f4e8ee', .1, .5, .2)]),
 'sundaev': V('함흥순대국', '#26201e', '#f4efe6', 'yeon'),
 'will': (1500, 110, '#6a1f34', [N('We Will, COFFEE', '#f6f0ea', .29, 'mo6', x) for x in (.18, .5, .82)], []),
 'cof': (260, 260, '#1e1c1e', [N('COFFEE', '#f6f6f4', .74, 'mo6', cy=.84)], [('b', '#f6f6f4', .24, .16, .7, .68, .055, .2), R_('#1e1c1e', .2, .1, .74, .3), ('b', '#f6f6f4', .66, .3, .84, .52, .045, .1), ('e', '#f6f6f4', .4, .42, .03), ('e', '#f6f6f4', .55, .42, .03), ('l', '#f6f6f4', .03, [(.38, .52), (.47, .57), (.57, .52)])]),
 'pizza': (1300, 110, '#ddd6c6', [N('PIZZA  PASTA  WINE  BAR', '#6a5c4c', .84, 'mj', sp=.14)], []),
 'ssint': (1000, 210, '#efe9e4', [N('삼성인테리어', '#3a3034', .6, 'g8', .35, .52)], [('p', '#8a2f4a', [(.62, 0), (1, 0), (1, 1), (.84, 1)]), ('p', '#c47a92', [(.58, 0), (.62, 0), (.84, 1), (.8, 1)])]),
 'ebada': (1400, 200, None, [N('에바다교회', '#4a3ac0', .46, 'g9', .33, .52, ol='#b9b4f0', ow=.03), N('기도원', '#5aa88a', .32, 'mjb', .79, .48, bold=.02)], [R_('#e0305a', .02, .42, .085, .58), R_('#e0305a', .043, .2, .062, .86)]),
 'homsys': (1500, 200, '#4a90d0', [N('HOMSYS', '#f8fbfc', .3, 'bhs', .55, .56), N('욕실·타일·수전', '#eaf3fa', .2, 'g8', .2, .5)], [('e', '#f0954a', .93, .46, .36), ('e', '#f8fbfc', .93, .46, .2)]),
 'bedm': (1200, 130, '#f4f5f7', [N('귀뚜라미', '#2f5fd0', .3, 'g9', .17), N('보일러', '#f0642a', .22, 'g9', .47)], [R_('#2f5fd0', .62, 0, 1, 1)]),
 'kint': (900, 160, '#2f5f48', [N('STUDIO KINT', '#c9d6b4', .84, 'mo3', sp=.08)], [('b', '#1f4434', 0, 0, 1, 1, .05, 0)]),
 'wellee': (1300, 150, None, [N('WELLEÉ MARS', '#ecebe6', .6, 'mo6', .36, .5, sp=.06), N('BARBERSHOP', '#d4d2cc', .26, 'mo5', .84, .6, sp=.06)], []),
 'siloam': (900, 180, None, [N('실로암교회', '#3f78d8', .92, 'bhs', ol='#dfe9fa', ow=.05)], []),
 'siloam2': (420, 300, '#d9e6ea', [N(c, '#234a9a', .2, 'g9', cx=x, cy=y) for c, x, y in (('실', .26, .19), ('로', .26, .5), ('암', .26, .81), ('교', .74, .32), ('회', .74, .68))], [R_('#4a5a60', .49, 0, .51, 1)]),
 'siloam3': (420, 300, '#d9e6ea', [N(c, '#234a9a', .2, 'g9', cx=x, cy=y) for c, x, y in (('실', .26, .19), ('로', .26, .5), ('암', .26, .81), ('기', .74, .19), ('도', .74, .5), ('원', .74, .81))], [R_('#4a5a60', .49, 0, .51, 1)]),
 'tax': (1100, 170, None, [N('이호신 세무회계사무소', '#f2f3f8', .84, 'g8', .55)], [('e', '#7a80c8', .06, .5, .34), ('e', '#dfe2f4', .06, .44, .14)]),
 'hy': (900, 170, '#b9b7b6', [N('hy', '#e0508a', .1, 'mo6', .17, .52)], [('b', '#f6f5f3', .03, .16, .62, .84, .34, .34), R_('#f6f5f3', .06, .3, .59, .7), ('e', '#f09a3a', .25, .42, .08), ('e', '#5ab06a', .28, .6, .07)]),
 'tadis': (900, 180, '#c9c9ce', [N('테디스', '#3a3a42', .36, 'g9', .27), N('에스테틱', '#3a3a42', .36, 'g7', .7)], []),
 'bath': (1300, 190, '#3a4654', [N('BATHPLAN', '#f2f4f6', .36, 'mo6', .62, .52), N('대림 바스플랜', '#dfe5ea', .24, 'g8', .16, .5)], [('e', '#f2f4f6', .87, .54, .2), ('e', '#f2f4f6', .9, .52, .22), ('e', '#f2f4f6', .935, .5, .2), ('e', '#f2f4f6', .965, .4, .13), R_('#f2f4f6', .858, .56, .882, .86), R_('#f2f4f6', .925, .56, .95, .86)]),
 'bath2': (1500, 110, '#20242c', [N('평화타일 종합공사', '#eef0f2', .36, 'g8', .23), N('대림 바스플랜', '#eef0f2', .26, 'g8', .84)], []),
 'anook': (900, 190, None, [N('ANOOK', '#1c1c20', .92, 'mo6', bold=.035)], []),
 'jeil': (700, 150, None, [N('제일학원', '#aeb8c8', .84, 'mjb', sp=.1, bold=.02)], []),
 'jeilb': (900, 320, '#3f3a86', [N('제일학원', '#f6f6fb', .38, 'g9', .25, .62), N('책임지는 교육', '#dcdcf0', .24, 'g7', .25, .26), N('리드', '#f8f2ea', .22, 'g8', .78, .58)], [R_('#e0562e', .5, 0, 1, 1)]),
 'tn': (1400, 180, '#1e1c20', [N('태능숯불갈비', '#f6e4ea', .78, 'mjb', sp=.16, ol='#d8607a', ow=.045, bold=.03)], []),
 'minam': (760, 280, '#5fc0c4', [N('미남손', '#f8fcfc', .8, 'dh', sp=.12, sh='#2f8a90')], []),
 'nore': (900, 330, '#7a1a20', [N('노래연습장', '#fbf4ec', .6, 'pen', .62, .5, ol='#1c0c0e', ow=.03, bold=.018)], [R_('#a02a2a', x / 16, 0, x / 16 + .02, 1) for x in range(16)] + [('e', '#f4e6dc', .17, .52, .24), ('e', '#8a1f24', .17, .52, .19)]),
 'norev': V('싸이버노래연습장', '#7a1a20', '#f8ecdc', 'mjb'),
 'gawi': (1300, 190, '#232126', [N('가위손', '#f4f2f0', .44, 'mjb', .3, .5, sp=.14, bold=.02), N('HAIR SALON', '#f0eeec', .32, 'mo6', .8, .54)], []),
 'yogurt': (1000, 190, None, [N('요거트퍼플', '#fbf8fe', .8, 'bhs', .5, .5, ol='#6a3ab4', ow=.12)], [R_('#6a3ab4', .03, .42, .97, .62)]),
 'diana': (460, 330, None, [N('DIANA♥', '#e86aa4', .5, 'mo6', .46, .34), N('키즈파티룸', '#5a3a6a', .74, 'jua', .5, .62)], [('e', c, x, y, r + d) for c, d in (('#e86aa4', .035), ('#fdf6fa', 0)) for x, y, r in ((.2, .5, .22), (.38, .34, .26), (.62, .34, .26), (.8, .5, .22), (.64, .66, .26), (.36, .66, .26), (.5, .5, .3))]),
 'koki': (1200, 190, '#26242c', [N(c, col, .105, 'jua', .2 + i * .135, .5, ol='#f2efe4', ow=.06) for i, (c, col) in enumerate(zip('코끼리', ('#e8b92e', '#e8b92e', '#e8b92e')))] + [N(c, '#f8f6f0', .075, 'jua', .62 + i * .14, .5) for i, c in enumerate('당구장')], [R_('#eceaf0', 0, 0, 1, .2), R_('#eceaf0', 0, .8, 1, 1), ('e', '#8a5ac8', .075, .5, .36), ('e', '#f2efe4', .075, .56, .14)] + [('e', c, .62 + i * .14, .5, .46) for i, c in enumerate(('#c83a6a', '#3a4a8a', '#3a9a8a'))]),
 'blues': (1400, 260, '#dddde6', [N('Smooth Blues', '#eeeef6', .5, 'mo6', .33, .54, ol='#4a4a84', ow=.06), N('BAR', '#26263a', .2, 'mo6', .74, .52)], [('p', '#26263a', [(.895, .5), (.935, .14), (.975, .5)]), R_('#26263a', .91, .5, .96, .84), R_('#dddde6', .925, .56, .945, .74)]),
 'dul': (1000, 220, '#1e1a1c', [N('둘둘', '#f2e6cc', .28, 'bhs', .36, .52, ol='#6a4a2a', ow=.05), N('치킨', '#f2e6cc', .28, 'bhs', .8, .52, ol='#6a4a2a', ow=.05)], [('e', '#d8283a', .56, .42, .13), ('e', '#d8283a', .605, .42, .13), ('p', '#d8283a', [(.533, .48), (.632, .48), (.583, .84)])]),
 'bbc': (700, 300, '#4a3a2c', [N('Elephant Billiard', '#efe6d0', .84, 'mo5', cy=.26), N('BAR CAFE', '#e8b93a', .66, 'mo6', cy=.6)], [('e', '#8a5ac8', .06, .2, .07)]),
 'gsw': (1200, 250, '#c8242c', [N('금수원', '#fdfaf4', .48, 'mjb', .47, .52, sp=.16, bold=.03), N('대중식사', '#c8242c', .12, 'g9', .085, .5), N('중화요리', '#c8242c', .17, 'g9', .88, .5)], [R_('#fbf6f0', .01, .3, .16, .7), R_('#fbf6f0', .775, .26, .985, .74), R_('#a01a22', 0, .93, 1, 1)]),
 'gswp': (260, 760, '#fbf9f6', [N(c, '#c8242c', .5, 'g9', cy=.2 + i * .2) for i, c in enumerate('중화요리')], []),
 'bija': (1200, 190, None, [N('비자요가', '#8af0e4', .72, 'g9', .46, .46, sp=.3, ol='#1c6a68', ow=.06)], [R_('#1c2428', .02, .5, .98, .8)]),
 'choco': (1500, 200, None, [N('쇼콜리디아', '#3a5aa0', .7, 'yeon', .44, .5, sp=.24, bold=.02)], []),
 'hatha': (700, 190, None, [N('하타요가', '#3f6ab0', .84, 'g7', sp=.1)], []), 'power': (700, 190, None, [N('파워요가', '#3f6ab0', .84, 'g7', sp=.1)], []),
 'yeoil': (1000, 290, '#f6f2f0', [N('여일축산', '#26222a', .56, 'g9', .66, .46, sp=.1), N('축산물 도·소매', '#4a444a', .24, 'g7', .66, .84)], [('b', '#e8542e', .05, .14, .29, .86, .4, .08), R_('#e8542e', .08, .2, .26, .8), ('p', '#fbf6f2', [(.08, .36), (.13, .3), (.2, .34), (.25, .24), (.23, .46), (.26, .6), (.2, .56), (.17, .74), (.14, .58), (.09, .66), (.12, .48)])]),
 'manv': V('만화방', '#d8342e', '#fbfbf6', 'g9'), 'yurim': V('유림', '#3a4ac0', '#f8f8fc', 'g9'),
 'study': (1100, 230, None, [N('S', '#e0304a', .12, 'pen', .1, .44, bold=.05), N('tudy', '#3a3ab0', .3, 'jua', .31, .54), N('Mate', '#26263a', .36, 'jua', .72, .56)], []),
 'hanwoo': (1200, 190, '#241c1a', [N('만족', '#ecd9b4', .24, 'yeon', .2), N('오향', '#a05ac0', .24, 'yeon', .48), N('족발', '#ecd9b4', .24, 'yeon', .76)], []),
 'yagu': (1400, 180, None, [N('성동야구아카데미', '#f8f5f0', .84, 'g9', .55, .5, ol='#3a2a24', ow=.08, sh='#3a2a24')], [('e', '#3a2a24', .06, .5, .44), ('e', '#f8f5f0', .06, .5, .36), ('l', '#d83a3a', .05, [(.045, .24), (.055, .5), (.045, .76)]), ('l', '#d83a3a', .05, [(.077, .24), (.067, .5), (.077, .76)])]),
 'mujin': (1300, 180, '#1e1c1c', [N('무진주', '#f6f3ee', .27, 'yeon', .48, .5, bold=.03), N('푸줏간', '#e0303a', .3, 'yeon', .83, .5, bold=.03), N('고기전문', '#e0303a', .2, 'yeon', .15, .5)], [R_('#2c2a2a', 0, y, 1, y + .03) for y in (.2, .45, .7)]),
 'jeilw': (1700, 150, '#26366a', [N(t, '#eef2fa', w, 'g8', x, sp=.14) for t, w, x in (('책임지는교육', .25, .16), ('제일학원', .19, .47), ('제일학원', .19, .78))], [s_ for x in (.335, .625, .94) for s_ in (('l', '#dfe7f6', .09, [(x - .02, .34), (x + .012, .34), (x - .014, .66), (x + .02, .66)]),)]),
 'jeilq': (1500, 150, '#1e2440', [N(t, '#f6f8fd', w, 'pen', x, bold=.05) for t, w, x in (('게으른', .2, .17), ('자', .06, .36), ('들어', .14, .52), ('오지', .13, .7), ('말라!', .14, .89))], []),
 'jeilv': (420, 1100, '#26366a', [N('제일', '#f6f7fb', .68, 'g9', cy=.24), N('게으른 자', '#eef2fa', .56, 'pen', .46, .41, bold=.03), N('들어오지', '#eef2fa', .46, 'pen', .58, .5, bold=.03), N('말라!', '#eef2fa', .32, 'pen', .68, .59, bold=.03), N('학원', '#f6f7fb', .68, 'g9', cy=.76)], []),
 'parco': (1600, 170, None, [N('PARCO   MUSUMAK', '#f4f2ec', .94, 'mo6', sl=-.18, sp=.08, bold=.02)], []),
 'hamp': (1000, 190, '#1e1c1c', [N('함평마을', '#e9e6de', .46, 'yeon', .68, .5, bold=.03, sp=.06), N('추어탕·전골탕', '#d8c83a', .34, 'g8', .22, .5)], []),
 'color': (900, 420, '#3f9a5a', [N('컴퓨터자동조색전문점', '#f4c23a', .74, 'g8', .56, .18), N('방수공사/바닥공사', '#f4f8f0', .7, 'g9', .52, .46), N('페인트공사', '#f4f8f0', .5, 'g9', .52, .74)], [('e', '#26366a', .1, .18, .1), ('e', '#f4f8f0', .1, .18, .06), ('e', '#e0503a', .1, .18, .035)]),
 'gabal': (240, 800, '#2f86dc', [N(c, '#fbfdfd', .62, 'g9', cy=.14 + i * .22) for i, c in enumerate('가발상담')], [R_('#1f66b4', 0, .965, 1, 1)]),
 'nassi': (1500, 190, None, [N(c, col, w, 'jua', x, .5, bold=.02) for c, col, w, x in (('나나', '#f09a4a', .2, .14), ('씽크', '#e8386a', .2, .42), ('공장', '#e8b04a', .2, .7))], []),
 'metal': (1000, 170, '#a9a59e', [N('금속제조', '#2f3a7a', .44, 'g9', cx=.3, sp=.08)], []),

 'smart': (1000, 420, '#e0705a', [N('삼성', '#f6f2e0', .3, 'g9', .25, .58), N('할인', '#6ab4ec', .24, 'g9', .54, .58), N('마트', '#f6f2e0', .28, 'g9', .82, .58), N('담배', '#f6ecd8', .14, 'g8', .46, .2)], [('b', '#f2d6c6', 0, 0, 1, 1, .03, 0)]),
 'scyber': (1000, 420, '#f3ede4', [N('삼성', '#8a1f26', .27, 'g9', .2, .36), N('싸이버', '#26221f', .42, 'g9', .64, .36)], [R_('#c8323a', 0, .7, 1, 1)]),
 'scyber2': (1400, 180, '#eef0ee', [N('삼성싸이버', '#26221f', .5, 'g9', .36, .5), N('부동산', '#3f3c3a', .22, 'g8', .78, .56)], [R_('#c8323a', 0, .9, 1, 1)]),
 'sdan': (1000, 400, '#f2d232', [N('단지내', '#d8342a', .24, 'g9', .18, .38), N('래미안', '#2a4aa0', .28, 'g9', .47, .38), N('공인중개사', '#2f7a4a', .28, 'g8', .8, .4)], [R_('#e0bc1e', 0, .68, 1, 1)]),
 'spiano': (260, 800, '#c83a66', [N(c, '#fbf4f0', w, 'g9', cy=y) for c, w, y in (('가', .34, .08), ('온', .34, .19), ('피', .6, .38), ('아', .6, .61), ('노', .6, .85))], []),
 'swash': (260, 900, '#dfe6f2', [N(c, col, .56, 'g9', cy=.13 + i * .2) for i, (c, col) in enumerate(zip('삼성세탁', ('#2f56b4', '#2f56b4', '#d8342e', '#d8342e')))], [R_('#2f56b4', 0, .86, 1, 1)]),
 'sint': (900, 180, '#d4d8dc', [N('수인테리어', '#2c3a5a', .72, 'mjb', sp=.1, bold=.02)], []),
})
b.SIGN2 = {}; b.FIXED = {'rm', 'rmd', *('n' + str(k) for k in APT), *('d' + str(k) for k in APT)}; SHOPC = b.SHOPC
NAME = {'hanwoo': '만족오향족발', 'eng_': '', 'homsys': 'HOMSYS', 'imart': '아이마트 안경·콘택트', 'siloam2': '실로암교회(창)', 'siloam3': '실로암기도원(창)', 'cof': 'COFFEE', 'bath2': '평화타일·대림바스플랜', 'koki': '코끼리당구장', 'blues': 'Smooth Blues BAR', 'dul': '둘둘치킨', 'study': 'Study Mate', 'mujin': '무진주', 'jeilq': '제일학원 표어(창)', 'bbc': 'Elephant Billiard', 'nassi': '나나씽크공장', 'smart': '삼성할인마트', 'scyber': '삼성싸이버', 'sdan': '단지내래미안', 'hy': 'hy', 'gawi': '가위손 HAIR SALON', 'hamp': '함평마을', 'gswp': '중화요리(세로)', 'diana': 'DIANA 키즈파티룸', 'tadis': '테디스에스테틱', 'bedm': '귀뚜라미보일러', 'ebada': '에바다교회 기도원', 'wellee': 'WELLEÉ MARS', 'will': 'We Will, COFFEE', 'eng': '영어·수학', 'gatev': '금호삼성래미안(세로)', 'jeilw': '제일학원(가로 띠)', 'jeilv': '제일학원(세로)', 'jeil4': '임대문의', 'color': '컴퓨터자동조색전문점', 'cu': 'CU', 'hy': 'hy', 'hanaw': '하나아파트(옥상)'}; sname = lambda k: NAME.get(k) or (b.SIGNS[k][3][0][0] if isinstance(b.SIGNS[k][3][0][0], str) and len(b.SIGNS[k][3][0][0]) > 1 else b.sname(k))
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
    def win(d, x0, y0, x1, y1, n=2, fr='#e8ebec', gl=('#3f7f84', '#4a8c90', '#35706f', '#5a9a9c')):
        d.rectangle((x0, y0, x1, y1), fill=hx(fr)); w = (x1 - x0 - 6) / n
        for i in range(n): a = x0 + 4 + i * w; d.rectangle((a, y0 + 5, a + w - 4, y1 - 5), fill=hx(q.choice(gl))); d.polygon([(a, y0 + 5), (a + w * .5, y0 + 5), (a, y0 + (y1 - y0) * .6)], fill=hx('#7fb4b4'))
    im = Image.new('RGB', (512, 1024), hx('#eef0f1')); d = ImageDraw.Draw(im)                      # 굽은 발코니(층 4개): 청록 유리 + 세로살 난간
    for f_ in range(4):
        y = f_ * 256; d.rectangle((0, y, 512, y + 22), fill=hx('#dfe3e6')); win(d, 10, y + 26, 502, y + 236, 4); d.rectangle((0, y + 150, 512, y + 158), fill=hx('#f6f7f7')); [d.rectangle((x, y + 150, x + 5, y + 240), fill=hx('#f6f7f7')) for x in range(0, 512, 20)]; d.rectangle((0, y + 236, 512, y + 256), fill=hx('#c3cad0'))
    T['rm_bow'] = noise(im, 2, 93), [1, 11.6]
    im = Image.new('RGB', (512, 1024), hx('#eceeef')); d = ImageDraw.Draw(im)                      # 앞면 벽: 작은 창 + 회색 세로 홈
    for f_ in range(4): y = f_ * 256; win(d, 150, y + 60, 362, y + 186, 2); d.rectangle((0, y + 250, 512, y + 255), fill=hx('#d5d9dc')); q.random() < .6 and d.rectangle((392, y + 150, 470, y + 206), fill=hx('#cfd4d6'))
    T['rm_w'] = noise(im, 2, 95), [1, 11.6]
    im = Image.new('RGB', (1024, 1024), hx('#e9ebec')); d = ImageDraw.Draw(im); [d.line([(x, 0), (x, 1024)], fill=hx('#dcdfe1'), width=2) for x in range(0, 1024, 24)]      # 뒷면: 넓은 창 + 난간, 좁은 창
    for f_ in range(4):
        y = f_ * 256; win(d, 40, y + 40, 400, y + 214, 3); d.rectangle((30, y + 140, 410, y + 147), fill=hx('#8a949c')); [d.rectangle((x, y + 140, x + 4, y + 214), fill=hx('#8a949c')) for x in range(32, 410, 18)]; win(d, 520, y + 100, 660, y + 140, 2); win(d, 760, y + 50, 960, y + 190, 2); d.rectangle((0, y + 236, 440, y + 250), fill=hx('#aab3ba'))
    T['rm_b'] = noise(im, 2, 97), [9.0, 11.6]
    im = Image.new('RGB', (256, 1024), hx('#9fb0ba')); d = ImageDraw.Draw(im)                       # 계단실 유리 띠
    for f_ in range(4): y = f_ * 256; d.rectangle((20, y + 10, 236, y + 200), fill=hx(q.choice(['#3a5f86', '#446a90', '#4f769a']))); d.rectangle((120, y, 134, y + 256), fill=hx('#dfe5e8')); d.rectangle((0, y + 214, 256, y + 244), fill=hx('#e6e9ea'))
    T['rm_st'] = noise(im, 2, 99), [1, 11.6]
    im = Image.new('RGB', (512, 512), hx('#6f8599')); d = ImageDraw.Draw(im); [d.line([(x, 0), (x, 512)], fill=hx('#62788c'), width=4) for x in range(0, 512, 32)]; [d.line([(0, y), (512, y)], fill=hx('#7d93a6'), width=3) for y in (0, 256)]; T['rm_s'] = noise(im, 3, 101), [5, 5.8]
    im = Image.new('RGB', (512, 512), hx('#aeb6bb')); d = ImageDraw.Draw(im); [d.line([(0, y), (512, y)], fill=hx('#98a1a7'), width=4) for y in range(0, 512, 128)]; T['rm_g'] = noise(im, 4, 103), [6, 6]
    im = Image.new('RGB', (512, 512), hx('#b9ada0')); d = ImageDraw.Draw(im); [(d.rectangle((x, 0, x + 26, 512), fill=hx(q.choice(['#a8987f', '#b3a48c', '#9c8d76'])))) for x in range(0, 512, 32)]; [d.rectangle((x, 0, x + 12, 512), fill=hx('#8f9699')) for x in (0, 256)]; T['soundw'] = noise(im, 4, 105), [4, 4.6]
    im = Image.new('RGB', (512, 512), hx('#a39f98')); d = ImageDraw.Draw(im)                       # 무늬 콘크리트 옹벽
    for y in range(0, 512, 64):
        x = -q.randint(0, 50)
        while x < 512: w = q.choice([48, 72, 96, 120]); h = q.choice([32, 64]); d.rectangle((x + 2, y + 2, x + w - 3, y + h - 3), fill=hx(q.choice(['#aba79f', '#9c988f', '#b2aea6', '#94908a']))); x += w
    d.rectangle((0, 0, 512, 8), fill=hx('#85817a')); d.rectangle((0, 0, 7, 512), fill=hx('#7f7b74')); T['rwall'] = noise(im, 7, 107), [5, 4.6]
    a = Image.new('RGBA', (256, 256), (0, 0, 0, 0)); d = ImageDraw.Draw(a); [d.rectangle((x + 10, 8, x + 20, 256), fill=hx('#e2b08a') + (255,)) for x in range(0, 256, 32)]; [d.rectangle((0, y, 256, y + 14), fill=hx('#d9a47c') + (255,)) for y in (26, 226)]; T['ofence'] = a, [1.6, 1.5]
    im = Image.new('RGB', (512, 512), hx('#4f7a35')); d = ImageDraw.Draw(im); [d.ellipse((x, y, x + r_, y + r_ * .8), fill=hx(q.choice(['#3f6a2a', '#5c8a3e', '#6a9a48', '#47722f', '#557f38']))) for _ in range(900) for x, y, r_ in [(q.randint(-20, 512), q.randint(-20, 512), q.randint(14, 34))]]; T['ivy'] = noise(im, 5, 109), [3, 3]
    im = Image.new('RGB', (512, 512), hx('#c0a63a')); T['mustard'] = noise(im, 5, 111), [5, 5]; T['orng'] = noise(f('#d98f5c'), 4, 113), [5, 5]
    im = Image.new('RGB', (512, 1024), hx('#e6e4de')); d = ImageDraw.Draw(im)                      # 하나아파트 발코니
    for f_ in range(4): y = f_ * 256; win(d, 16, y + 20, 496, y + 176, 4, '#4a3a36'); d.rectangle((0, y + 176, 512, y + 184), fill=hx('#3a2e2c')); [d.rectangle((x, y + 150, x + 4, y + 236), fill=hx('#3a2e2c')) for x in range(0, 512, 22)]; d.rectangle((0, y + 236, 512, y + 256), fill=hx('#d3cfc6'))
    T['hn_b'] = noise(im, 2, 115), [1, 11.6]
    for k, (im, s) in T.items(): u = io.BytesIO(); im.save(u, 'WEBP', quality=84, method=4, exact=True); o[k] = (u.getvalue(), s)
    return o, cell
MASKS = (*T4.MASKS, 'lfence', 'yrail', 'ofence')
if __name__ == '__main__':
    o, c = textures(); P = Image.new('RGB', (1720, 2600), (120, 124, 126)); x = y = 0
    for k in list(o)[-19:]:
        im = Image.open(io.BytesIO(o[k][0])).convert('RGBA'); im.thumbnail((200, 150)); P.paste(im, (x, y), im); ImageDraw.Draw(P).text((x, y), k, fill=(255, 255, 0)); x += 205
        if x > 1500: x, y = 0, y + 155
    y += 160; x = 0
    for k, v in c.items():
        if k in b.SIGNS:
            im = Image.open(io.BytesIO(o[v[0]][0])).convert('RGBA'); w, h = im.size; im = im.crop((int(v[1] * w), int(v[2] * h), int(v[3] * w), int(v[4] * h))); im.thumbnail((240, 110)); P.paste(im, (x, y), im); x += 245
            if x > 1500: x, y = 0, y + 112
    P.save(sys.argv[1], quality=88)

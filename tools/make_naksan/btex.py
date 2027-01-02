# 무늬는 금호삼성래미안 것을 같이 쓰고 안내판 글자만 바꾼다
import os, importlib.util
H_ = os.path.dirname(os.path.abspath(__file__)); _s = importlib.util.spec_from_file_location('sm_btex', os.path.join(H_, '../make_samsung/btex.py')); T5 = importlib.util.module_from_spec(_s); _s.loader.exec_module(T5); b, N, R_ = T5.b, T5.N, T5.R_
B_ = lambda a, c='', bg='#5a3d26', fg='#f3e6c8': (900, 260, bg, [N(a, fg, min(.86, len(a) * .12), 'mjb', cy=.5 if not c else .38)] + ([N(c, fg, .5, 'g7', cy=.78)] if c else []), [('b', fg, .02, .06, .98, .94, .03, .08)])
MAP = [('p', '#8fb36a', [(.3, .12), (.62, .14), (.7, .5), (.66, .9), (.4, .92), (.26, .5)]), ('l', '#f3ead2', .03, [(.36, .2), (.56, .26), (.6, .45), (.5, .62), (.58, .86)]), ('l', '#8a7a62', .05, [(.4, .14), (.62, .22), (.65, .45), (.56, .62), (.64, .88)]), ('e', '#c8402e', .5, .6, .04)]
b.SIGNS = {'hp': B_('흥인지문공원'), 'ns': B_('낙산공원'), 'nj': B_('낙산정'), 'j1': B_('제1전망광장'), 'j2': B_('제2전망광장'), 'j3': B_('제3전망광장'), 'pl': B_('놀이광장'), 'top': B_('낙산 정상', '124.4m'), 'road': B_('한양도성 순성길', '낙산구간', '#3d4a3a'), 'ih': B_('이화마을'), 'js': B_('장수마을'), 'v369': B_('369성곽마을'), 'hh': B_('한양도성 순성길', '혜화문 방면', '#3d4a3a'),
           'mus': (1400, 200, None, [N('한양도성박물관', '#33363a', .92, 'g8')], []), 'sdc': (1400, 150, None, [N('서울디자인지원센터', '#5a5f63', .92, 'g7')], []), 'hall': (1000, 170, None, [N('낙산전시관', '#33363a', .9, 'g8')], []), 'gym': (900, 170, None, [N('낙산체육관', '#f3ead8', .9, 'g8')], []), 'wc': (500, 170, '#2f6fb0', [N('화장실', '#fbfbf8', .7, 'g9')], []),
           'map': (600, 420, '#e9e4d4', [N('한양도성 낙산구간 안내도', '#3a3632', .8, 'g8', cy=.06)], MAP)}
b.SIGNS = {k: (int(v[0] * .7), int(v[1] * .7), *v[2:]) for k, v in b.SIGNS.items()}; b.SIGN2 = {}; b.FIXED = set(b.SIGNS); SHOPC = b.SHOPC; sname = lambda k: k
def textures(): return T5.textures()
MASKS = T5.MASKS

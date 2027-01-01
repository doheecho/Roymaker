# 무늬는 금호삼성래미안 것을 같이 쓰고 안내판·현판 글자만 바꾼다
import os, importlib.util
H_ = os.path.dirname(os.path.abspath(__file__)); _s = importlib.util.spec_from_file_location('sm_btex', os.path.join(H_, '../make_samsung/btex.py')); T5 = importlib.util.module_from_spec(_s); _s.loader.exec_module(T5); b, N, R_ = T5.b, T5.N, T5.R_
B_ = lambda a, c, bg='#5a3d26', fg='#f3e6c8': (900, 260, bg, [N(a, fg, min(.86, len(a) * .12), 'mjb', cy=.5 if not c else .38)] + ([N(c, fg, .5, 'g7', cy=.78)] if c else []), [('b', fg, .02, .06, .98, .94, .03, .08)])
V_ = lambda t, fg: (200, 180 * len(t), None, [N(c, fg, .7, 'mjb', cy=(i + .5) / len(t)) for i, c in enumerate(t)], [])
MAP = [('p', '#8fb36a', [(.05, .2), (.6, .12), (.95, .3), (.9, .85), (.3, .9), (.06, .7)]), ('l', '#f3ead2', .03, [(.1, .6), (.3, .45), (.5, .5), (.7, .35), (.88, .5)]), ('l', '#f3ead2', .03, [(.3, .45), (.42, .8), (.72, .72), (.7, .35)]), ('e', '#c8402e', .5, .5, .04)]
b.SIGNS = {'park': B_('장충단공원', ''), 'yg': (1200, 200, '#1f5a46', [N('장충리틀야구장', '#f6f6ee', .88, 'g9')], []), 'ygs': (1400, 260, '#16382e', [N('장충 리틀 야구장', '#f4e08a', .6, 'g9', .5, .5)], []), 'bi': V_('장충단', '#3a3632'), 'bih': (400, 120, None, [N('장충단비', '#4a4642', .8, 'g8')], []),
 'pari': V_('파리장서비', '#3a3632'), 'parih': (500, 120, None, [N('한국유림독립운동', '#4a4642', .94, 'g8')], []), 'lee': V_('이한응선생비', '#3a3632'), 'leeh': (500, 120, None, [N('기념비', '#4a4642', .5, 'g8')], []), 'supyo': B_('수표교', '', '#4a4642'), 'mem': (1200, 190, None, [N('장충단 기억의 공간', '#33363a', .94, 'g8')], []),
 'gate': B_('게이트볼장', '', '#3c5a3a'), 'cafe': (1400, 180, None, [N('하우스 커피 앤 디저트', '#f3ead8', .94, 'mjb')], []), 'wc': (500, 170, '#2f6fb0', [N('화장실', '#fbfbf8', .7, 'g9')], []), 'home': (300, 150, '#16382e', [N('HOME', '#f6f6ee', .8, 'mo6')], []), 'vis': (300, 150, '#16382e', [N('GUEST', '#f6f6ee', .8, 'mo6')], []),
 'num': (1400, 420, '#101a17', [N('1 2 3 4 5 6   R H E', '#e9efe9', .9, 'mo6', cy=.16), N('0 0 1 0 2 0   3 7 0', '#f2c84a', .9, 'mo6', cy=.48), N('0 1 0 0 0 0   1 4 1', '#f2c84a', .9, 'mo6', cy=.82)], []),
 'map': (600, 420, '#e9e4d4', [N('장충단공원 안내도', '#3a3632', .7, 'g8', cy=.06)], MAP)}
b.SIGNS = {k: (int(v[0] * .7), int(v[1] * .7), *v[2:]) for k, v in b.SIGNS.items()}; b.SIGN2 = {}; b.FIXED = set(b.SIGNS); SHOPC = b.SHOPC; sname = lambda k: k
def textures(): return T5.textures()
MASKS = T5.MASKS

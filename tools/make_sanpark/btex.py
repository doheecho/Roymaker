# 무늬는 금호삼성래미안 것을 같이 쓰고 안내판·현판 글자만 바꾼다
import os, importlib.util
H_ = os.path.dirname(os.path.abspath(__file__)); _s = importlib.util.spec_from_file_location('sm_btex', os.path.join(H_, '../make_samsung/btex.py')); T5 = importlib.util.module_from_spec(_s); _s.loader.exec_module(T5); b, N, R_ = T5.b, T5.N, T5.R_
B_ = lambda a, c, bg='#5a3d26', fg='#f3e6c8': (900, 260, bg, [N(a, fg, min(.86, len(a) * .12), 'mjb', cy=.5 if not c else .38)] + ([N(c, fg, .5, 'g7', cy=.78)] if c else []), [('b', fg, .02, .06, .98, .94, .03, .08)])
V_ = lambda t, fg: (200, 180 * len(t), None, [N(c, fg, .7, 'mjb', cy=(i + .5) / len(t)) for i, c in enumerate(t)], [])
MAP = [('p', '#8fb36a', [(.05, .2), (.6, .12), (.95, .3), (.9, .85), (.3, .9), (.06, .7)]), ('l', '#f3ead2', .03, [(.1, .6), (.3, .45), (.5, .5), (.7, .35), (.88, .5)]), ('l', '#f3ead2', .03, [(.3, .45), (.42, .8), (.72, .72), (.7, .35)]), ('e', '#c8402e', .5, .5, .04)]
b.SIGNS = {'ebs': B_('응봉근린공원', '', '#3c5a3a'), 'ghs': B_('금호산', '정상 가는 길'), 'peakb': B_('금호산', '해발 140m'), 'badm': (900, 170, None, [N('배드민턴장', '#2f4a63', .94, 'g9')], []), 'tun': (700, 135, None, [N('금호터널', '#3a3a3a', .9, 'g9')], []), 'mhb': B_('무학봉근린공원', ''), 'nan': B_('난계로소공원', '', '#3c5a3a'), 'oul': B_('어울림소공원', '', '#3c5a3a'), 'peak1': V_('무학봉', '#3a3632'), 'peak2': V_('큰매봉', '#3a3632'), 'h1': (400, 120, None, [N('해발 90.1m', '#4a4642', .9, 'g8')], []), 'h2': (400, 120, None, [N('해발 119.2m', '#4a4642', .9, 'g8')], []),
 'dhs': B_('대현산', '큰매봉 가는 길'), 'gym': (1200, 190, None, [N('대현산체육관', '#2f4a63', .94, 'g9')], []), 'pk': (900, 200, '#2f6fb0', [N('공영주차장', '#fbfbf8', .6, 'g9', .6), N('P', '#fbfbf8', .1, 'mo6', .13)], []), 'book': (1200, 170, None, [N('대현산 숲속책쉼터', '#f3ead8', .94, 'mjb')], []), 'map': (600, 420, '#e9e4d4', [N('공원 안내도', '#3a3632', .5, 'g8', cy=.06)], MAP), 'pav1': (500, 150, '#2f2a26', [N('무학정', '#e9d9a8', .7, 'mjb')], []), 'pav2': (500, 150, '#2f2a26', [N('매봉정', '#e9d9a8', .7, 'mjb')], [])}
b.SIGN2 = {}; b.FIXED = set(b.SIGNS); SHOPC = b.SHOPC; sname = lambda k: k
def textures(): return T5.textures()
MASKS = T5.MASKS

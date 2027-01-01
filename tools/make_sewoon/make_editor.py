# 세운상가 간판 편집기(sewoon_sign_editor.html): NODE_MODULES=… python3 make_editor.py 출력폴더 (build.py 다음에). make_venezia/make_editor.py를 바꿔 쓴다
import os, sys, json; H = os.path.dirname(os.path.abspath(__file__)); s = open(H + '/../make_venezia/make_editor.py', encoding='utf8').read(); C = json.load(open(H + '/centers.json')); S = 1.56; b = C['signs']
P = [[f'{k}.glb', round((c[0] - b[0]) / S, 3), 0, round((c[1] - b[1]) / S, 3)] for k, c in C.items() if k != 'signs']
for x, y in (("""P = [['ctx/%s.glb' % k, 0, 0, 0] for k in ("land", "mall", "towers")]""", 'P = ' + json.dumps(P)), ('venezia-shop-signs', 'sewoon-shop-signs'), ('place_베네치아간판.glb', 'place_세운_간판.glb'), ('베네치아메가몰', '세운상가'), ('venezia_sign_editor', 'sewoon_sign_editor')): assert x in s, x; s = s.replace(x, y)
exec(compile(s, __file__, 'exec'))

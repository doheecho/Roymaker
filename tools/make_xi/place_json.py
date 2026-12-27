# 기존 동을 놓을 자리(모델 좌표)를 merge.mjs가 읽는 placed.json으로 쓴다
from place import *
b = {'xi101': (0, D), 'xi102': (0, D), 'xi103': (0, D), 'xi104': (0, D), 'hr201': (7.2, H1), 'hr202': (6.2, H2), 'house': (5.4, HOUSE), 'jm': (0, LOT), 'play': (7.2, H1 + .06)}
PL['play'] = (PL['hr201'][0], PL['hr201'][1] + 3, 0, 1, 1)
json.dump({k: dict(t=[X(PL[k][0]), Y(b[k][1]) - b[k][0] * PL[k][4], Z(PL[k][1])], r=PL[k][2], s=[PL[k][3], PL[k][4], PL[k][3]]) for k in b}, open(os.path.join(HERE, 'placed.json'), 'w'), indent=0)

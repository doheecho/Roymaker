# 카카오맵 일반지도(1단계) 타일에서 읽은 자리 → 게임 raw. 1px = 0.2869m = 0.448 raw. 기준 타일 = 중심 (494571, 1128200)
# 카카오 좌표 → raw 식은 make_cheonggyecheon/kakao.py, 차이 (-25, +5.5)는 광화문광장 블록과 같은 값
import os, sys, numpy as np
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_cheonggyecheon'))
import kakao as _K
OFF = np.array([-25., 5.5]); U = .625 * 1600 / 1394
def D(x, y): p = _K.K2R((494571 + (x - 697) * U, 1128200 - (y - 432) * U)) - _K.OFF + OFF; return (float(p[0]), float(p[1]))
def D_(*q): return [D(*p) for p in q]
a_ = lambda x, y: D(-660 + x / 1.5, y / 1.5 - 860)      # 네 장으로 나눠 확대한 그림(북서 a·북동 b·남서 c·남동 d)의 자리
b_ = lambda x, y: D(140 + x / 1.5, y / 1.5 - 860)
c_ = lambda x, y: D(-660 + x / 1.5, 40 + y / 1.5)
d_ = lambda x, y: D(140 + x / 1.5, 40 + y / 1.5)

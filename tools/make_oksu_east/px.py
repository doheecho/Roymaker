# 옥수역 동쪽 블록: 카카오 스카이뷰(2560×1600, 1px = 0.3333m) px → 게임 raw
# 자리는 기준 지도(../basemap.py) 그대로: 카카오맵을 좌표(504249, 1123272)로 연 화면과 사진을 맞대(맞은 점 3063개, 회전 0) 그 자리가 사진 px C0임을 쟀다
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from basemap import kakao, M
KP = M / 3; C0 = (1308.35, 795.2); _c = kakao(504249, 1123272)
TX, TZ = _c[0] - C0[0] * KP, _c[1] - C0[1] * KP
def E(x, y): return (TX + x * KP, TZ + y * KP)
def P_(x, z): return ((x - TX) / KP, (z - TZ) / KP)

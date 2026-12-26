#!/usr/bin/env python3
"""
서울 강북 14개 자치구 주요 간선도로·도시고속화도로망 생성기
(마포·은평·서대문·종로·중·용산·성동·광진·동대문·중랑·성북·강북·도봉·노원 — 서울특별시 경계 내부·한강 이북 전용)

네이버 지도(map_west.webp · map_wide.webp) 및 위성사진(sat_wide.webp) 기준:
  - 기존 map_data.js 도로와 끝점 자동 스냅(<=32m) 및 중복 구간 자동 제외
  - 동일 고도(grade=0) 간선도로 교차점 자동 분할·정렬 → 횡단보도·정지선·신호등·차량 회전 자동 생성
  - 고가 도시고속화도로(내부순환로·북부간선도로, grade=1)는 지상 간선 위를 입체 통과
  - 강변북로·동부간선도로는 한강·중랑천 수면 밖 제방 위로 정렬하고 river_data.js 수면 침수 여부 자동 검증
  - 모든 map_data.js 항목을 map_editor.html 호환 한 줄 형식으로 출력

사용법:
  python3 tools/build_gangbuk_roads.py --preview   # 검증 오버레이 6장 + 통계 출력 (map_data.js 미수정)
  python3 tools/build_gangbuk_roads.py --apply     # map_data.js 갱신
"""

import json
import math
import os
import re
import subprocess
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MAP_DATA = os.path.join(REPO, "map_data.js")
SCR = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/f623513b-1986-483a-b624-66e731f899d1/scratch"

# ── 서울 강북 주요 간선도로 및 도시고속화도로 정의 (네이버 지도 실측 raw 좌표) ──
# 각 항목:
#   name     : 도로명 (주석 표시)
#   width    : 도로 차도폭 (raw m, 위성사진 실측 기준 ≈ 실측m × 1.46)
#   lanes    : 왕복 차로 수
#   sidewalk : 편측 보도폭 (raw m, expressway는 0)
#   kind     : "car" | "expressway"
#   grade    : 0 = 지상 간선(상호 교차 분할), 1 = 고가 고속화도로(elev), 2 = 강변/하천 고속화도로
#   dual     : True면 좌우 복선(offset ±14m) 고속화도로 생성
#   elev     : 고가 높이 (raw m)
#   pts      : [[x, z], ...]
ROADS = [
    # =====================================================================
    # 1. 마포구 · 서대문구 남부 · 용산구 서부 (서남 강북)
    # =====================================================================
    {
        "name": "강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)",
        "width": 24, "lanes": 4, "sidewalk": 0, "kind": "expressway", "grade": 2, "dual": True,
        "pts": [
            [-9950, 4280], [-10150, 3850], [-10450, 3440], [-10950, 3150],
            [-11460, 2860], [-11740, 2400], [-12180, 1980], [-12840, 1820],
            [-13500, 1740], [-14320, 1930], [-15020, 1900], [-15750, 1600],
            [-16120, 1240], [-16620, 840], [-17420, 210], [-17880, -240],
            [-18060, -790], [-18580, -1080], [-19220, -1580], [-20000, -2140],
            [-20820, -2760], [-21620, -3340], [-22080, -3650],
        ],
    },
    {
        "name": "충정로·신촌로·양화로(서대문~충정로~아현~이대~신촌~홍대~합정~양화대교 북단)",
        "width": 38, "lanes": 8, "sidewalk": 6, "kind": "car", "grade": 0,
        "pts": [
            [-7702.3, -2250.9], [-8180, -1960], [-8550, -1480], [-8730, -1100],
            [-9150, -880], [-9600, -760], [-10380, -670], [-10950, -640],
            [-11780, -560], [-12180, -560], [-12580, -400], [-13250, -580],
            [-13850, -660], [-14450, -150], [-15050, 400], [-15600, 960], [-16080, 1210],
        ],
    },
    {
        "name": "마포대로(아현~애오개~공덕~마포~마포대교 북단)",
        "width": 42, "lanes": 8, "sidewalk": 7, "kind": "car", "grade": 0,
        "pts": [
            [-9600, -760], [-9880, -80], [-10150, 750], [-10380, 1480],
            [-10720, 2000], [-11000, 2320], [-11430, 2820],
        ],
    },
    {
        "name": "백범로(삼각지~효창공원앞~공덕~대흥~서강대~신촌로터리)",
        "width": 32, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [-7695.0, 2980.0], [-8120, 2860], [-8580, 2660], [-9250, 2320],
            [-9880, 1940], [-10380, 1480], [-11050, 1220], [-11620, 1080],
            [-12180, 740], [-12560, 320], [-12580, -400],
        ],
    },
    {
        "name": "원효로(남영 서측~효창~원효대교 북단)",
        "width": 26, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [-7590.0, 2530.0], [-8120, 2860], [-8800, 3220], [-9520, 3540], [-10100, 3810],
        ],
    },
    {
        "name": "만리재로(서울역 서측~공덕오거리)",
        "width": 24, "lanes": 4, "sidewalk": 4, "kind": "car", "grade": 0,
        "pts": [
            [-7450.0, 1290.0], [-7680, 720], [-8350, 940], [-9150, 1220], [-9780, 1400], [-10380, 1480],
        ],
    },
    {
        "name": "독막로(공덕~대흥 남측~광흥창~상수~합정)",
        "width": 26, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [-10380, 1480], [-11000, 1600], [-11800, 1380], [-12500, 1150],
            [-12900, 1120], [-13740, 1120], [-14320, 1180], [-15040, 1140], [-15600, 960],
        ],
    },
    {
        "name": "토정로(마포~용강~광흥창 남측~상수~합정)",
        "width": 22, "lanes": 4, "sidewalk": 4, "kind": "car", "grade": 0,
        "pts": [
            [-11000, 2320], [-11640, 2180], [-12320, 1740], [-12860, 1480],
            [-13700, 1340], [-14320, 1180],
        ],
    },
    {
        "name": "서강로(서강대교 북단~광흥창~신촌로터리)",
        "width": 32, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [-12840, 1780], [-12900, 1120], [-12740, 380], [-12580, -400],
        ],
    },
    {
        "name": "성산로(충정로~금화터널~세브란스~연희IC~연남~마포구청~성산대교 북단)",
        "width": 38, "lanes": 8, "sidewalk": 6, "kind": "car", "grade": 0,
        "pts": [
            [-8730, -1100], [-9250, -1480], [-9700, -1820], [-10700, -2420],
            [-11600, -1880], [-12180, -1620], [-13120, -2180], [-13980, -2250],
            [-15080, -2480], [-16120, -2100], [-17100, -1520], [-17820, -800], [-17880, -240],
        ],
    },
    {
        "name": "월드컵로(합정~망원~마포구청~월드컵경기장~상암월드컵공원)",
        "width": 36, "lanes": 8, "sidewalk": 6, "kind": "car", "grade": 0,
        "pts": [
            [-15600, 960], [-15750, 340], [-16080, -320], [-16640, -1150],
            [-17240, -1720], [-17780, -2220], [-18400, -2680], [-19200, -3250],
            [-20180, -3920], [-21150, -4520],
        ],
    },
    {
        "name": "월드컵북로(홍대입구~연남~가좌~DMC 남측~상암DMC 서단)",
        "width": 34, "lanes": 6, "sidewalk": 6, "kind": "car", "grade": 0,
        "pts": [
            [-13850, -660], [-14380, -1520], [-15050, -2450], [-15850, -3150],
            [-16950, -3880], [-17950, -4680], [-19150, -5180], [-20350, -5650],
            [-21250, -5880],
        ],
    },
    {
        "name": "수색로(성산로 연남~가좌역~DMC역~수색역~수색교 서울 경계)",
        "width": 38, "lanes": 8, "sidewalk": 6, "kind": "car", "grade": 0,
        "pts": [
            [-13980, -2250], [-14840, -2420], [-15440, -2800], [-16280, -3340],
            [-17100, -3840], [-17940, -4500], [-18840, -5160], [-19780, -5780],
        ],
    },
    {
        "name": "연희로(신촌~연대~연희IC~서대문구청~홍제)",
        "width": 30, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [-12580, -400], [-12880, -1250], [-13120, -2180], [-13160, -3150],
            [-12920, -4080], [-12620, -4780], [-12120, -5680],
        ],
    },
    {
        "name": "가좌로·모래내로(DMC~북가좌~명지대~서대문구청)",
        "width": 28, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [-17100, -3840], [-16480, -4320], [-15500, -4400], [-14320, -4540],
            [-13400, -4820], [-12620, -4780],
        ],
    },
    {
        "name": "증산로(월드컵경기장~DMC~증산역~새절역~응암역~역촌~구산역)",
        "width": 32, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [-17780, -2220], [-17540, -2960], [-17100, -3840], [-16450, -4600],
            [-15950, -5250], [-15450, -6150], [-15100, -7650], [-15100, -8650], [-15150, -9650],
        ],
    },
    {
        "name": "가양대로(가양대교 북단~상암DMC~수색교 서울 경계)",
        "width": 34, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [-22080, -3650], [-21600, -4120], [-21150, -4520], [-20450, -5180], [-19780, -5780],
        ],
    },

    # =====================================================================
    # 2. 은평구 · 서대문구 북부 · 종로구 서북 (서북 강북)
    # =====================================================================
    {
        "name": "통일로(서대문~독립문~무악재~홍제~녹번~불광~연신내~구파발~진관 서울 경계)",
        "width": 38, "lanes": 8, "sidewalk": 6, "kind": "car", "grade": 0,
        "pts": [
            [-8180, -1960], [-8600, -2560], [-9050, -3150], [-9680, -3720],
            [-10320, -4480], [-10940, -5280], [-11380, -5950], [-11960, -6750],
            [-12480, -7820], [-13040, -8850], [-13450, -9580], [-14040, -10420],
            [-14480, -11220], [-14520, -12200], [-14550, -13300], [-14680, -14350],
            [-15240, -15280], [-15750, -15950],
        ],
    },
    {
        "name": "사직로 서측 연장(사직~독립문역)",
        "width": 36, "lanes": 8, "sidewalk": 6, "kind": "car", "grade": 0,
        "pts": [
            [-7703.3, -3588.6], [-8380, -3400], [-9050, -3150],
        ],
    },
    {
        "name": "연서로(응암~역촌~구산~연신내~진관 은평뉴타운)",
        "width": 30, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [-15100, -7650], [-14640, -8300], [-14200, -9150], [-14820, -9700],
            [-14920, -10450], [-14480, -11220], [-13650, -11950], [-13000, -12850], [-12750, -13850],
        ],
    },
    {
        "name": "은평로(새절~응암~은평구청~녹번역)",
        "width": 28, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [-15450, -6150], [-14650, -7100], [-13900, -7750], [-13150, -8100], [-12480, -7820],
        ],
    },
    {
        "name": "진흥로(구산동~구산역~역촌역~불광역~구기터널 서측)",
        "width": 30, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [-16200, -9200], [-15150, -9650], [-14200, -9150], [-13450, -9580],
            [-12500, -9820], [-11400, -9900], [-10450, -9850],
        ],
    },
    {
        "name": "진흥로 동측·비봉길(구기터널 동측~평창문화로)",
        "width": 26, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [-8950, -9350], [-8250, -8950], [-7699.9, -8954.3],
        ],
    },
    {
        "name": "서오릉로(역촌~구산~갈현~서오릉 입구 서울 경계)",
        "width": 28, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [-14200, -9150], [-15150, -9650], [-15850, -10450], [-16450, -11250], [-16750, -11750],
        ],
    },
    {
        "name": "진관로·은평뉴타운 간선(구파발~은평뉴타운~진관동)",
        "width": 28, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [-14680, -14350], [-13850, -14250], [-12750, -13850], [-12700, -14900], [-13650, -15500], [-15240, -15280],
        ],
    },
    {
        "name": "자하문로·세검정로(효자동~청운~부암~세검정~평창)",
        "width": 26, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [-6985.6, -4962.0], [-7280, -5450], [-7650, -6250],
            [-8020, -7120], [-8180, -7980], [-7699.9, -8954.3],
        ],
    },
    {
        "name": "세검정로 서측(세검정~홍은사거리~홍제역)",
        "width": 28, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [-8180, -7980], [-8950, -7600], [-9800, -7200], [-10600, -6750], [-11380, -5950],
        ],
    },

    # =====================================================================
    # 3. 내부순환로 & 북부간선도로 (서울 강북 고가 도시고속화도로)
    # =====================================================================
    {
        "name": "내부순환로 서측 고가(성산대교 북단~연남~연희~홍은~홍지문터널 서측)",
        "width": 26, "lanes": 6, "sidewalk": 0, "kind": "expressway", "grade": 1, "elev": 12,
        "pts": [
            [-17880, -240], [-17400, -1080], [-16520, -1720], [-15500, -2260],
            [-14680, -2780], [-13950, -3580], [-13200, -4520], [-12450, -5520],
            [-11820, -6480], [-10950, -7140], [-9750, -7320],
        ],
    },
    {
        "name": "내부순환로 동측 고가(평창~정릉~길음~월곡~하월곡~마장~성동JC)",
        "width": 26, "lanes": 6, "sidewalk": 0, "kind": "expressway", "grade": 1, "elev": 12,
        "pts": [
            [-7700, -8750], [-6800, -9650], [-5600, -9780], [-4450, -9680],
            [-3300, -9350], [-2000, -8650], [-850, -8320], [400, -8580],
            [1680, -8680], [2120, -7820], [2480, -6700], [2880, -5600],
            [3180, -4500], [3360, -3520], [3220, -2580], [2760, -1620],
            [2350, -750], [2250, 120], [2598, 423],
        ],
    },
    {
        "name": "북부간선도로 고가(하월곡~월릉~묵동~화랑대~신내IC 서울 경계)",
        "width": 26, "lanes": 6, "sidewalk": 0, "kind": "expressway", "grade": 1, "elev": 12,
        "pts": [
            [1680, -8680], [2550, -8920], [3500, -9350], [4580, -9880],
            [5750, -10520], [7050, -10850], [8350, -10850], [9650, -10950],
            [10750, -10720], [11550, -10120],
        ],
    },

    # =====================================================================
    # 4. 도심 · 성북구 · 동대문구 서부 (중부 강북)
    # =====================================================================
    {
        "name": "율곡로 동측(창덕궁~원남동~이화사거리~흥인지문 북측)",
        "width": 36, "lanes": 8, "sidewalk": 6, "kind": "car", "grade": 0,
        "pts": [
            [-4719.3, -3948.4], [-4020, -3920], [-3450, -3880], [-2950, -3850], [-2584.8, -3569.2],
        ],
    },
    {
        "name": "창경궁로(을지로4가~종로4가~원남동~창경궁~혜화로터리)",
        "width": 32, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [-3900, -2150], [-3950, -3050], [-4020, -3920], [-4000, -4550], [-3300, -4960],
        ],
    },
    {
        "name": "대학로 북측 연장(혜화역~혜화로터리)",
        "width": 32, "lanes": 6, "sidewalk": 6, "kind": "car", "grade": 0,
        "pts": [
            [-3051.1, -4356.1], [-3300, -4960],
        ],
    },
    {
        "name": "동소문로(혜화로터리~한성대입구~성신여대입구~길음역~미아사거리)",
        "width": 36, "lanes": 8, "sidewalk": 6, "kind": "car", "grade": 0,
        "pts": [
            [-3300, -4960], [-2600, -5650], [-1900, -6180], [-1150, -6720],
            [-450, -7600], [-20, -8380], [620, -9350], [1020, -10180],
        ],
    },
    {
        "name": "성북로(한성대입구~성북동)",
        "width": 24, "lanes": 4, "sidewalk": 4, "kind": "car", "grade": 0,
        "pts": [
            [-2600, -5650], [-3250, -6250], [-4000, -6850], [-4850, -7350],
        ],
    },
    {
        "name": "정릉로·아리랑로(국민대~정릉~아리랑고개~성신여대입구)",
        "width": 28, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [-3921.2, -9633.5], [-3100, -9150], [-2250, -8700], [-1550, -8250],
            [-1000, -7650], [-1150, -6720],
        ],
    },
    {
        "name": "보문로 북측(신설동~보문역~성신여대입구)",
        "width": 28, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [-125.1, -3206.2], [-450, -4150], [-720, -5120], [-950, -5950], [-1150, -6720],
        ],
    },
    {
        "name": "안암로·인촌로(보문역~안암역~고려대역~청량리)",
        "width": 26, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [-720, -5120], [680, -5600], [1350, -6150], [2350, -5600], [3080, -4560],
        ],
    },
    {
        "name": "고산자로·종암로(제기동~고려대역~종암사거리~길음·미아사거리)",
        "width": 36, "lanes": 8, "sidewalk": 6, "kind": "car", "grade": 0,
        "pts": [
            [1972.7, -4714.4], [1620, -5500], [1350, -6150], [1120, -7100],
            [760, -8220], [780, -9150], [1020, -10180],
        ],
    },
    {
        "name": "화랑로 서측(종암사거리~월곡역~상월곡역~돌곶이역~석계역)",
        "width": 34, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [1120, -7100], [1850, -7650], [2480, -8150], [3280, -8750],
            [4320, -9520], [4780, -9920], [5680, -10520],
        ],
    },
    {
        "name": "왕산로(용두~제기동~청량리역~시립대입구~회기~중랑교)",
        "width": 38, "lanes": 8, "sidewalk": 6, "kind": "car", "grade": 0,
        "pts": [
            [887.9, -3374.9], [1550, -3650], [2380, -4040], [3080, -4560],
            [3780, -5250], [4450, -5980], [5150, -6720], [5700, -7220],
        ],
    },
    {
        "name": "이문로(회기~외대앞역~신이문역~석계역)",
        "width": 28, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [4450, -5980], [4950, -7080], [5480, -8300], [5600, -9550], [5680, -10520],
        ],
    },

    # =====================================================================
    # 5. 강북구 · 도봉구 · 성북구 북부 (북부 강북)
    # =====================================================================
    {
        "name": "도봉로(미아사거리~미아~수유~쌍문~방학~도봉산 서울 경계)",
        "width": 38, "lanes": 8, "sidewalk": 6, "kind": "car", "grade": 0,
        "pts": [
            [1020, -10180], [520, -11250], [220, -12450], [160, -13550],
            [200, -14480], [650, -15250], [1280, -16250], [1850, -17250],
            [2350, -18450], [2650, -19520], [2900, -20650], [3180, -21550],
        ],
    },
    {
        "name": "삼양로(길음~삼양사거리~삼양~화계~가오리~4.19~솔밭공원~북한산우이)",
        "width": 28, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [-20, -8380], [-400, -9550], [-950, -10850], [-1220, -11950],
            [-1200, -13050], [-1150, -14100], [-1220, -15100], [-1550, -16200],
            [-1800, -17550], [-1780, -18750],
        ],
    },
    {
        "name": "한천로(장안~휘경~돌곶이~장위~꿈의숲~번동~창동~방학역)",
        "width": 28, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [6120, -4620], [5750, -5850], [5120, -7120], [4720, -8450],
            [4320, -9520], [4050, -10850], [3300, -11850], [2500, -12850],
            [1950, -13850], [1580, -14900], [1920, -16000], [2320, -17050],
            [2720, -18000], [2650, -19520],
        ],
    },
    {
        "name": "덕릉로(수유역~번동~월계~중계역~중계본동)",
        "width": 28, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [200, -14480], [1150, -14250], [1950, -13850], [2750, -13550],
            [3520, -13820], [4450, -14650], [5450, -15450], [6450, -15900], [7450, -16350],
        ],
    },
    {
        "name": "오패산로·월계로(미아사거리~북서울꿈의숲~월계~광운대~공릉)",
        "width": 26, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [1020, -10180], [1850, -10550], [2650, -11200], [3300, -11850],
            [4250, -12450], [5050, -12750], [5850, -12550], [6620, -12150],
        ],
    },
    {
        "name": "노해로(쌍문역~창동역~창동교~노원역~상계역~불암산)",
        "width": 30, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [1280, -16250], [2150, -16600], [3080, -17180], [4020, -17420],
            [4920, -17750], [5950, -18050], [6950, -18450], [7600, -18650],
        ],
    },
    {
        "name": "마들로(월계~녹천역~창동역~도봉구청~도봉산 서울 경계)",
        "width": 26, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [4250, -12450], [3950, -14200], [3680, -15750], [3080, -17180],
            [3220, -18350], [3360, -19650], [3480, -21450],
        ],
    },
    {
        "name": "방학로·해등로(방학~방학역~도봉구청 / 쌍문~녹천)",
        "width": 24, "lanes": 4, "sidewalk": 4, "kind": "car", "grade": 0,
        "pts": [
            [150, -18350], [1350, -18450], [2350, -18450], [3220, -18350],
        ],
    },
    {
        "name": "삼양로~수유 연결(가오리~수유역)",
        "width": 26, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [-1220, -15100], [-520, -14800], [200, -14480],
        ],
    },

    # =====================================================================
    # 6. 노원구 · 중랑구 북부 (동북 강북)
    # =====================================================================
    {
        "name": "동부간선도로(성동 중랑천 합류부~군자~장안~중랑~월계~창동~수락산 서울 경계)",
        "width": 26, "lanes": 6, "sidewalk": 0, "kind": "expressway", "grade": 1, "elev": 6,
        "pts": [
            [2598, 423], [3600, 620], [4600, 950], [5450, 720], [6080, -180],
            [6700, -1180], [7180, -2380], [7420, -3720], [7120, -5020],
            [6650, -6180], [6320, -7450], [6350, -8750], [6380, -10150],
            [6180, -11350], [5680, -12450], [5080, -13550], [4520, -14750],
            [4260, -15850], [4020, -17050], [3860, -18250], [3580, -19650],
            [3620, -20850], [3880, -21550],
        ],
    },
    {
        "name": "동일로(영동대교 북단~성수~송정~군자교~면목~중랑~중화~먹골~태릉입구~공릉~하계~중계~노원~마들~수락산 서울 경계)",
        "width": 40, "lanes": 8, "sidewalk": 6, "kind": "car", "grade": 0,
        "pts": [
            [5220.0, 2480.0], [5520, 1650], [5960, 520], [6550, -780],
            [7080, -2050], [7320, -3400], [7420, -4650], [7380, -6150],
            [7150, -7300], [7450, -8600], [7280, -9850], [6950, -10850],
            [6620, -12150], [6050, -13850], [5450, -15450], [4920, -17750],
            [4480, -19050], [4150, -20650], [4180, -21550],
        ],
    },
    {
        "name": "노원로(공릉~하계~중계~상계~수락산)",
        "width": 32, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [6620, -12150], [6750, -13650], [6550, -15050], [6150, -16650],
            [5950, -18050], [5550, -19350], [4950, -20450], [4180, -21550],
        ],
    },
    {
        "name": "한글비석로(하계역~은행사거리~상계~불암산역/당고개)",
        "width": 32, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [6050, -13850], [7050, -14850], [7450, -16350], [7600, -17850],
            [7450, -19350], [7380, -20250],
        ],
    },
    {
        "name": "수락산로(수락산역~상계~불암산역)",
        "width": 28, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [4150, -20650], [5350, -20450], [6500, -20300], [7380, -20250],
        ],
    },
    {
        "name": "화랑로 동측(석계역~태릉입구역~화랑대역~육사 서울 경계)",
        "width": 36, "lanes": 8, "sidewalk": 6, "kind": "car", "grade": 0,
        "pts": [
            [5680, -10520], [6950, -10850], [7950, -10900], [8950, -11050],
            [10150, -11550], [11050, -12300],
        ],
    },
    {
        "name": "봉화산로(태릉입구~먹골~봉화산역~신내역)",
        "width": 30, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [6950, -10850], [7850, -10550], [8850, -10450], [9850, -10200], [10720, -9750],
        ],
    },
    {
        "name": "신내로(신내IC~신내역~망우로)",
        "width": 30, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [10750, -10720], [10720, -9750], [10700, -8750], [10650, -7650],
        ],
    },

    # =====================================================================
    # 7. 동대문구 동부 · 중랑구 남부 · 성동구 동부 · 광진구 (동부 강북)
    # =====================================================================
    {
        "name": "망우로(중랑교~중랑역~상봉역~망우역~망우리고개 서울 경계)",
        "width": 38, "lanes": 8, "sidewalk": 6, "kind": "car", "grade": 0,
        "pts": [
            [5700, -7220], [6400, -7180], [7150, -7300], [8150, -7450],
            [9400, -7550], [10650, -7650], [11520, -7500],
        ],
    },
    {
        "name": "겸재로(휘경~겸재교~면목역~용마산로)",
        "width": 26, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [5750, -5850], [6650, -6150], [7380, -6150], [8900, -6150], [9880, -6150],
        ],
    },
    {
        "name": "사가정로(청량리~전농~장안교~면목~사가정역)",
        "width": 32, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [3080, -4560], [4150, -4580], [5450, -4620], [6750, -4650],
            [7420, -4650], [8950, -4820], [9850, -4900],
        ],
    },
    {
        "name": "전농로(답십리역~전농사거리~시립대~회기)",
        "width": 26, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [4180, -2120], [4150, -3450], [4150, -4580], [4450, -5980],
        ],
    },
    {
        "name": "면목로(군자역~중곡~사가정역~면목역~상봉역)",
        "width": 28, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [7600, -420], [8050, -1550], [8450, -2850], [8750, -3950],
            [8950, -4820], [8900, -6150], [8550, -7450],
        ],
    },
    {
        "name": "용마산로(아차산역~용마산역~사가정 동측~망우~신내)",
        "width": 30, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [8950, 280], [9050, -850], [8920, -1950], [8950, -2950],
            [9350, -3950], [9720, -4900], [9880, -6150], [9900, -7550],
            [10150, -8850], [10550, -9800],
        ],
    },
    {
        "name": "천호대로(신답역~답십리역~장한평역~군자교~군자역~아차산역~광나루역~천호대교 북단)",
        "width": 42, "lanes": 8, "sidewalk": 7, "kind": "car", "grade": 0,
        "pts": [
            [3395.1, -2673.9], [4180, -2120], [5550, -1350], [6550, -780],
            [7600, -420], [8950, 280], [9950, 820], [10950, 1480], [11480, 1780],
        ],
    },
    {
        "name": "답십리로(청량리~답십리~장안동사거리~동일로)",
        "width": 28, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [3080, -4560], [3720, -3550], [4550, -3350], [5850, -3050], [7320, -3400],
        ],
    },
    {
        "name": "장한로(장한평역~장안동사거리~사가정로)",
        "width": 28, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [5550, -1350], [5850, -3050], [6120, -4620],
        ],
    },
    {
        "name": "능동로(청담대교 북단~건대입구역~어린이대공원역~군자역)",
        "width": 34, "lanes": 6, "sidewalk": 6, "kind": "car", "grade": 0,
        "pts": [
            [5960.0, 3620.0], [6300, 2750], [6520, 2220], [7050, 1250], [7600, -420],
        ],
    },
    {
        "name": "아차산로(뚝섬~성수역~건대입구역~구의역~강변역~광나루역)",
        "width": 36, "lanes": 8, "sidewalk": 6, "kind": "car", "grade": 0,
        "pts": [
            [2400.0, 2087.0], [3600, 1780], [4650, 1980], [5600, 2150],
            [6520, 2220], [7650, 2650], [8580, 2750], [9580, 2880],
            [10320, 2150], [10950, 1480],
        ],
    },
    {
        "name": "광나루로(성수~화양사거리~어린이대공원역~구의~광나루역)",
        "width": 32, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [4500, 1180], [5680, 1280], [7050, 1250], [8350, 1380],
            [9650, 1520], [10950, 1480],
        ],
    },
    {
        "name": "자양로(잠실대교 북단~자양사거리~구의역~아차산역)",
        "width": 32, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [8520, 4420], [8550, 3520], [8580, 2750], [8780, 1500], [8950, 280],
        ],
    },
    {
        "name": "뚝섬로·구의강변로(성수 동측~자양사거리~강변역)",
        "width": 28, "lanes": 6, "sidewalk": 5, "kind": "car", "grade": 0,
        "pts": [
            [5750.0, 3440.0], [6650, 3550], [7650, 3620], [8550, 3520],
            [9450, 3150], [9580, 2880],
        ],
    },
    {
        "name": "워커힐로(광나루역~워커힐~구리시 경계)",
        "width": 24, "lanes": 4, "sidewalk": 4, "kind": "car", "grade": 0,
        "pts": [
            [10950, 1480], [11650, 950], [12050, 150], [12380, -680],
        ],
    },
    {
        "name": "강변북로(동측 연장: 청담대교 북단~잠실대교~올림픽대교~천호대교~광진교~구리시 경계)",
        "width": 22, "lanes": 4, "sidewalk": 0, "kind": "expressway", "grade": 2, "dual": True,
        "pts": [
            [5955, 4139], [6750, 4420], [7650, 4640], [8520, 4560],
            [9250, 4100], [9850, 3450], [10350, 2850], [10920, 2240],
            [11460, 1760], [11720, 1440], [11810, 960], [11980, 480],
            [12080, 160], [12250, -200], [12360, -560],
        ],
    },
]


def load_existing_data():
    """Load existing ROAD_SEGMENTS (excluding our own generated block) & RIVERS via Node."""
    js = f"""
    import fs from "fs";
    import {{ RIVERS }} from "{REPO}/river_data.js";
    let src = fs.readFileSync("{MAP_DATA}", "utf8");
    src = src.replace(/  \\/\\/ ▼ 서울 강북 주요 간선도로망[\\s\\S]*?\\/\\/ ▲ 서울 강북 주요 간선도로망\\n/, "");
    const m = src.match(/export const ROAD_SEGMENTS = \\[([\\s\\S]*?)\\n\\];/);
    const arr = new Function("return [" + m[1] + "\\n]")();
    const roads = arr.map(r => ({{ a: r.a, b: r.b, w: r.width || 10, k: r.kind || "car", el: (r.elevA||0)>0 || (r.elevB||0)>0 || !!r.bridge }}));
    const water = RIVERS.filter(rv => rv.k === "w").map(rv => {{
      const pts = [];
      for (let i = 0; i < rv.p.length; i += 3) pts.push([rv.p[i], rv.p[i+1]]);
      return {{ n: rv.n, pts }};
    }});
    process.stdout.write(JSON.stringify({{ roads, water }}));
    """
    out = subprocess.check_output(["node", "--input-type=module", "-e", js], text=True)
    return json.loads(out)


def pt_in_poly(x, z, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, zi = poly[i]
        xj, zj = poly[j]
        if ((zi > z) != (zj > z)) and (x < (xj - xi) * (z - zi) / (zj - zi + 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def seg_intersect(a, b, c, d):
    r1x, r1z = b[0] - a[0], b[1] - a[1]
    r2x, r2z = d[0] - c[0], d[1] - c[1]
    den = r1x * r2z - r1z * r2x
    if abs(den) < 1e-5:
        return None
    t = ((c[0] - a[0]) * r2z - (c[1] - a[1]) * r2x) / den
    u = ((c[0] - a[0]) * r1z - (c[1] - a[1]) * r1x) / den
    if 0.01 < t < 0.99 and 0.01 < u < 0.99:
        return (a[0] + r1x * t, a[1] + r1z * t, t, u)
    return None


def dist_pt_seg(px, pz, a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]
    l2 = dx * dx + dz * dz
    if l2 < 1e-6:
        return math.hypot(px - a[0], pz - a[1])
    t = max(0.0, min(1.0, ((px - a[0]) * dx + (pz - a[1]) * dz) / l2))
    return math.hypot(px - (a[0] + dx * t), pz - (a[1] + dz * t))


def offset_dual(pts, half=15.0):
    n = len(pts)
    left, right = [], []
    for i, (x, z) in enumerate(pts):
        a = pts[max(0, i - 1)]
        b = pts[min(n - 1, i + 1)]
        dx, dz = b[0] - a[0], b[1] - a[1]
        l = math.hypot(dx, dz) or 1.0
        nx, nz = -dz / l, dx / l
        left.append([round(x + nx * half, 1), round(z + nz * half, 1)])
        right.append([round(x - nx * half, 1), round(z - nz * half, 1)])
    return left, right


def compile_roads(existing_roads, water_polys):
    # 1) Expand polylines into raw segments
    raw_segs = []
    for rd in ROADS:
        pts = [list(p) for p in rd["pts"]]
        if rd.get("dual"):
            # Dual carriageway (e.g. 강변북로): snap start to existing exact dual stubs if matching
            left, right = offset_dual(pts, 14.5)
            # Snap 강변북로 west/east ends cleanly to existing stubs
            if abs(pts[0][0] + 9950) < 20 and abs(pts[0][1] - 4280) < 20:
                left[0] = [-9935.6, 4275.9]
                right[0] = [-9964.4, 4284.1]
            elif abs(pts[0][0] - 5955) < 20 and abs(pts[0][1] - 4139) < 20:
                left[0] = [5950.0, 4158.0]
                right[0] = [5960.0, 4120.0]
            for side_idx, line in enumerate((left, list(reversed(right)))):
                for i in range(len(line) - 1):
                    raw_segs.append({
                        "a": line[i], "b": line[i + 1],
                        "width": rd["width"], "lanes": rd["lanes"], "sidewalk": 0,
                        "kind": rd["kind"], "grade": rd["grade"], "elev": rd.get("elev", 0),
                        "oneway": 1, "name": rd["name"],
                    })
        else:
            for i in range(len(pts) - 1):
                raw_segs.append({
                    "a": pts[i], "b": pts[i + 1],
                    "width": rd["width"], "lanes": rd["lanes"], "sidewalk": rd["sidewalk"],
                    "kind": rd["kind"], "grade": rd["grade"], "elev": rd.get("elev", 0),
                    "name": rd["name"],
                })

    # 2) Snap surface (grade=0) endpoints to existing road endpoints within 32m
    ex_ends = []
    for er in existing_roads:
        if er["w"] < 14 or er["el"]:
            continue
        ex_ends.append(er["a"])
        ex_ends.append(er["b"])
    for s in raw_segs:
        if s["grade"] != 0:
            continue
        for key in ("a", "b"):
            p = s[key]
            best, bd = None, 32.0
            for q in ex_ends:
                d = math.hypot(p[0] - q[0], p[1] - q[1])
                if d < bd:
                    bd, best = d, q
            if best is not None:
                s[key] = [round(best[0], 1), round(best[1], 1)]

    # 3) Cluster close grade=0 vertices (within 22m) so shared intersections have identical coords
    nodes = []
    def snap_node(pt):
        for n in nodes:
            if math.hypot(n[0] - pt[0], n[1] - pt[1]) < 22.0:
                return n
        p = [round(pt[0], 1), round(pt[1], 1)]
        nodes.append(p)
        return p

    for s in raw_segs:
        if s["grade"] == 0:
            s["a"] = snap_node(s["a"])
            s["b"] = snap_node(s["b"])

    # 4) Auto-split crossing grade=0 segments at exact intersection points
    surf = [s for s in raw_segs if s["grade"] == 0]
    other = [s for s in raw_segs if s["grade"] != 0]
    splits = [[] for _ in range(len(surf))]
    for i in range(len(surf)):
        for j in range(i + 1, len(surf)):
            sa, sb = surf[i], surf[j]
            if sa["name"] == sb["name"]:
                continue
            hit = seg_intersect(sa["a"], sa["b"], sb["a"], sb["b"])
            if hit:
                pt = snap_node([hit[0], hit[1]])
                splits[i].append((hit[2], pt))
                splits[j].append((hit[3], pt))

    final_surf = []
    for idx, s in enumerate(surf):
        if not splits[idx]:
            final_surf.append(s)
            continue
        pts_chain = [s["a"]]
        for _, pt in sorted(splits[idx], key=lambda x: x[0]):
            if math.hypot(pt[0] - pts_chain[-1][0], pt[1] - pts_chain[-1][1]) > 15.0:
                pts_chain.append(pt)
        if math.hypot(s["b"][0] - pts_chain[-1][0], s["b"][1] - pts_chain[-1][1]) > 15.0:
            pts_chain.append(s["b"])
        for k in range(len(pts_chain) - 1):
            ns = dict(s)
            ns["a"], ns["b"] = pts_chain[k], pts_chain[k + 1]
            final_surf.append(ns)

    # 5) Filter out zero-length or existing-road-duplicate segments
    all_segs = final_surf + other
    kept = []
    skipped_dup = 0
    for s in all_segs:
        seg_len = math.hypot(s["b"][0] - s["a"][0], s["b"][1] - s["a"][1])
        if seg_len < 12.0:
            continue
        # Check if redundant over an already-existing road in map_data.js
        if s["grade"] == 0:
            mx, mz = (s["a"][0] + s["b"][0]) / 2, (s["a"][1] + s["b"][1]) / 2
            ux, uz = (s["b"][0] - s["a"][0]) / seg_len, (s["b"][1] - s["a"][1]) / seg_len
            is_dup = False
            for er in existing_roads:
                if er["w"] < 14 or er["el"]:
                    continue
                if dist_pt_seg(mx, mz, er["a"], er["b"]) < 35.0:
                    el = math.hypot(er["b"][0] - er["a"][0], er["b"][1] - er["a"][1]) or 1.0
                    eux, euz = (er["b"][0] - er["a"][0]) / el, (er["b"][1] - er["a"][1]) / el
                    if abs(ux * eux + uz * euz) > 0.78:
                        if dist_pt_seg(s["a"][0], s["a"][1], er["a"], er["b"]) < 45.0 and dist_pt_seg(s["b"][0], s["b"][1], er["a"], er["b"]) < 45.0:
                            is_dup = True
                            break
            if is_dup:
                skipped_dup += 1
                continue
        kept.append(s)

    # 6) Water check on riverside expressways (grade == 2)
    w_boxes = []
    for wp in water_polys:
        xs = [p[0] for p in wp["pts"]]
        zs = [p[1] for p in wp["pts"]]
        w_boxes.append((wp["n"], min(xs), max(xs), min(zs), max(zs), wp["pts"]))

    def in_water(x, z):
        for n, x0, x1, z0, z1, poly in w_boxes:
            if x0 <= x <= x1 and z0 <= z <= z1 and pt_in_poly(x, z, poly):
                return n
        return None

    wet_warns = []
    for s in kept:
        if s["grade"] == 2:
            for k in range(11):
                t = k / 10.0
                x = s["a"][0] + (s["b"][0] - s["a"][0]) * t
                z = s["a"][1] + (s["b"][1] - s["a"][1]) * t
                wn = in_water(x, z)
                if wn:
                    wet_warns.append((s["name"], round(x, 1), round(z, 1), wn))
                    break

    print(f"Compiled {len(kept)} Gangbuk Seoul major road segments (skipped {skipped_dup} overlaps, grade=0: {sum(1 for s in kept if s['grade']==0)}, expressway: {sum(1 for s in kept if s['grade']>0)})")
    print(f"Riverside expressway water-overlap warnings: {len(wet_warns)}")
    for w in wet_warns[:15]:
        print("  WET:", w)
    return kept, wet_warns


def render_previews(existing_roads, new_segs):
    from PIL import Image, ImageDraw
    idx = json.load(open(os.path.join(REPO, "img/editor_naver/index.json")))
    SC, OX, OZ = 1.2367, 227.09, -302.86
    layers = {}
    for item in idx["layers"]["map"]:
        if "core" in item["file"]:
            continue
        layers[item["file"]] = (
            item["minX"] * SC + OX, item["minZ"] * SC + OZ,
            item["width"] * SC, item["depth"] * SC,
            Image.open(os.path.join(REPO, "img/editor_naver", item["file"])).convert("RGBA"),
        )

    def draw_box(out_name, rx0, rx1, rz0, rz1, out_w=1700, grid=1000):
        out_h = int(round(out_w * (rz1 - rz0) / (rx1 - rx0)))
        canvas = Image.new("RGBA", (out_w, out_h), (240, 240, 240, 255))
        for fn, (ix0, iz0, iw, ih, im) in layers.items():
            ix1, iz1 = ix0 + iw, iz0 + ih
            ox0, ox1 = max(rx0, ix0), min(rx1, ix1)
            oz0, oz1 = max(rz0, iz0), min(rz1, iz1)
            if ox1 <= ox0 or oz1 <= oz0:
                continue
            W, H = im.size
            crop = im.crop((max(0, int((ox0 - ix0) / iw * W)), max(0, int((oz0 - iz0) / ih * H)),
                            min(W, int((ox1 - ix0) / iw * W)), min(H, int((oz1 - iz0) / ih * H))))
            dx0, dx1 = int((ox0 - rx0) / (rx1 - rx0) * out_w), int((ox1 - rx0) / (rx1 - rx0) * out_w)
            dz0, dz1 = int((oz0 - rz0) / (rz1 - rz0) * out_h), int((oz1 - rz0) / (rz1 - rz0) * out_h)
            if dx1 > dx0 and dz1 > dz0:
                canvas.paste(crop.resize((dx1 - dx0, dz1 - dz0), Image.Resampling.LANCZOS), (dx0, dz0))

        W, H = canvas.size
        to_px = lambda x, z: ((x - rx0) / (rx1 - rx0) * W, (z - rz0) / (rz1 - rz0) * H)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)

        gx = (int(rx0) // grid) * grid
        while gx <= rx1:
            px = to_px(gx, rz0)[0]
            d.line([(px, 0), (px, H)], fill=(0, 0, 0, 60), width=1)
            d.text((px + 3, 4), f"x={gx}", fill=(160, 0, 0, 220))
            gx += grid
        gz = (int(rz0) // grid) * grid
        while gz <= rz1:
            pz = to_px(rx0, gz)[1]
            d.line([(0, pz), (W, pz)], fill=(0, 0, 0, 60), width=1)
            d.text((4, pz + 2), f"z={gz}", fill=(160, 0, 0, 220))
            gz += grid

        # Existing roads (magenta/blue)
        for r in existing_roads:
            ax, az = r["a"]; bx, bz = r["b"]
            if max(ax, bx) < rx0 or min(ax, bx) > rx1 or max(az, bz) < rz0 or min(az, bz) > rz1:
                continue
            col = (210, 0, 175, 190) if r["k"] != "expressway" else (0, 80, 255, 200)
            d.line([to_px(ax, az), to_px(bx, bz)], fill=col, width=2)

        # New Gangbuk roads (vivid green for arterials, vivid red-orange for expressways)
        for s in new_segs:
            ax, az = s["a"]; bx, bz = s["b"]
            if max(ax, bx) < rx0 or min(ax, bx) > rx1 or max(az, bz) < rz0 or min(az, bz) > rz1:
                continue
            col = (0, 175, 70, 245) if s["grade"] == 0 else (235, 55, 20, 245)
            d.line([to_px(ax, az), to_px(bx, bz)], fill=col, width=4 if s["width"] >= 34 else 3)
            for p in (s["a"], s["b"]):
                px, pz = to_px(*p)
                d.ellipse([px - 2, pz - 2, px + 2, pz + 2], fill=(0, 0, 0, 220))

        out_path = os.path.join(SCR, out_name)
        Image.alpha_composite(canvas, ov).convert("RGB").save(out_path, quality=88)
        print("Saved", out_path)

    draw_box("after_sector_1.jpg", -22500, -7000, -5000, 6200, 1750, 1000)
    draw_box("after_sector_2.jpg", -21000, -6500, -16000, -3500, 1750, 1000)
    draw_box("after_sector_3.jpg",  -8500,  4500,  -9000,  2000, 1700, 1000)
    draw_box("after_sector_4.jpg",  -5500,  5500, -21600, -7500, 1600, 1000)
    draw_box("after_sector_5.jpg",   3000, 13500, -21600, -6500, 1600, 1000)
    draw_box("after_sector_6.jpg",   2000, 14200,  -7500,  5500, 1700, 1000)


def apply_to_map_data(new_segs):
    lines = ["  // ▼ 서울 강북 주요 간선도로망 (tools/build_gangbuk_roads.py — 위성·지도 기준 서울 강북 14개구)"]
    for s in new_segs:
        a = f"[{s['a'][0]}, {s['a'][1]}]"
        b = f"[{s['b'][0]}, {s['b'][1]}]"
        parts = [f"a: {a}", f"b: {b}", f"width: {s['width']}", f"lanes: {s['lanes']}"]
        if s["sidewalk"] > 0:
            parts.append(f"sidewalk: {s['sidewalk']}")
        if s["kind"] == "expressway":
            parts.append('kind: "expressway"')
        if s.get("oneway"):
            parts.append(f"oneway: {s['oneway']}")
        if s["elev"] > 0:
            parts.append(f"elevA: {s['elev']}")
            parts.append(f"elevB: {s['elev']}")
        lines.append(f"  {{ {', '.join(parts)} }}, // {s['name']}")
    lines.append("  // ▲ 서울 강북 주요 간선도로망")
    block = "\n".join(lines) + "\n"

    src = open(MAP_DATA, encoding="utf-8").read()
    src = re.sub(r"  // ▼ 서울 강북 주요 간선도로망[\s\S]*?// ▲ 서울 강북 주요 간선도로망\n", "", src)
    i = src.index("export const ROAD_SEGMENTS = [")
    j = src.index("\n];", i)
    head = src[:j].rstrip()
    if re.search(r"\}\s*(//.*)?$", head.splitlines()[-1]):
        # ensure trailing comma before comment if needed
        last = head.splitlines()[-1]
        if not re.search(r"\},\s*(//.*)?$", last):
            head = head.rsplit("}", 1)[0] + "}," + head.rsplit("}", 1)[1]
    out = head + "\n" + block + src[j + 1:]
    open(MAP_DATA, "w", encoding="utf-8").write(out)
    print(f"Applied {len(new_segs)} segments to {MAP_DATA}")


def main():
    data = load_existing_data()
    segs, _ = compile_roads(data["roads"], data["water"])
    if "--preview" in sys.argv:
        render_previews(data["roads"], segs)
    if "--apply" in sys.argv:
        apply_to_map_data(segs)


if __name__ == "__main__":
    main()

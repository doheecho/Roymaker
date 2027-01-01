# 흥인지문(526)을 새 모델로 바꾼다: python3 apply_map.py 모델버전
import re, sys, os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../map_data.js'); s = open(F, encoding='utf8', newline='').read(); L = re.search(r'[^\n]*\{ id: 526, [^\n]*', s)[0]
y = re.search(r'\by: ([-\d.]+)', L)[1]; N = f'  {{ id: 526, name: "흥인지문(동대문)", floors: 2, type: "기타", x: -2028, z: -2878, y: {y}, model: "models/place_흥인지문_정밀.glb", rotationDeg: 0, scaleRatio: 1.56, ver: "{sys.argv[1]}" }},' + ('\r' if L.endswith('\r') else '')
open(F, 'w', encoding='utf8', newline='').write(s.replace(L, N)); print(N)

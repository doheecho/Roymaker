# 모델만 바꿨을 때: python3 apply_places.py 모델판(예 b2) [버전] → map_data.js의 장소 3900·3901·3912~ 줄만 고친다(길·정류장은 건드리지 않는다)
import sys, re, os
H = os.path.dirname(os.path.abspath(__file__)); ROOT = H + '/../../'; VER, V = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else ''
N = {3900: ('삼성본관 일대', '삼성본관일대'), 3901: ('삼성본관 일대 간판', '삼성본관일대간판'), 3912: ('대한상공회의소 건물', '삼성본관일대_상공회의소'), 3913: ('신한은행·부영 건물', '삼성본관일대_신한은행부영'), 3914: ('삼성본관·태평로빌딩 건물', '삼성본관일대_본관태평로빌딩'), 3915: ('부영태평빌딩 건물', '삼성본관일대_부영태평빌딩'), 3916: ('서소문로 건물', '삼성본관일대_서소문로'), 3917: ('세종대로7길 서쪽 건물', '삼성본관일대_서쪽'), 3918: ('서소문동 골목 건물', '삼성본관일대_골목'), 3919: ('서소문구역 공사장', '삼성본관일대_공사장')}
p = ROOT + 'map_data.js'; L = open(p, encoding='utf8', newline='').read().split('\n'); i0 = next(i for i, l in enumerate(L) if re.match(r'\s*\{ id: 3900,', l)); nl = '\r' if L[i0].endswith('\r') else ''
L = [l for l in L if not any(re.match(r'\s*\{ id: %d,' % i, l) for i in N)]
L[i0:i0] = [f'  {{ id: {i}, name: "{n}", floors: 1, type: "기타", x: -6760, z: -1290, model: "models/place_{f}.glb", ver: "{VER}", rotationDeg: 0, scaleRatio: 1.56, terrain: "baked", noBox: true, noLabel: true }}, // [삼성본관]' + nl for i, (n, f) in sorted(N.items(), key=lambda t: t[0] == 3901)]      # 간판은 건물을 다 불러온 다음에 뜨게 맨 뒤
open(p, 'w', encoding='utf8', newline='').write('\n'.join(L))
if V:
    for fn, pat in (('index.html', r'(neighborhood3d\.js\?v=)\w+'), ('neighborhood3d.js', r'(map_data\.js\?v=)\w+')): q = open(ROOT + fn, encoding='utf8', newline='').read(); q, k = re.subn(pat, r'\g<1>' + V, q); print(fn, k); open(ROOT + fn, 'w', encoding='utf8', newline='').write(q)

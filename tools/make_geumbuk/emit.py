# 땅 자료 새로 쓰기: python3 emit.py → ../../geumbuk_ground_data.js  (F 걷는 바닥, G 땅 메시, edge 둘레)
import gzip, base64, json, os
from ground import *
enc = lambda K: base64.b64encode(gzip.compress(np.diff(np.round(K * 100).astype(np.int32), axis=1, prepend=0).astype('<i2').tobytes(), 9, mtime=0)).decode()
G = gmesh(); g = np.minimum(G, F)
open(os.path.join(HERE, '../../geumbuk_ground_data.js'), 'w', encoding='utf8').write('// 금북초 블록(place_금북초블록.glb·place_금북초골목.glb) 땅 높이 — tools/make_geumbuk/emit.py 가 뽑은 파일, 손으로 고치지 않는다\n// o: [x0, z0, 칸, 열, 행](raw), G: 땅 메시(모델 바닥 밑), F: 걷고 달리는 바닥, edge: 블록 둘레(raw)\nexport const GEUMBUK_GROUND = ' + json.dumps({'o': OLDG['o'], 'G': enc(g), 'F': enc(F), 'edge': [[round(a, 1), round(b, 1)] for a, b in EDGE]}) + ';\n')
print('G(-107,-388)', samp(g, -107, -388), 'G(-10,-390)', samp(g, -10, -390))

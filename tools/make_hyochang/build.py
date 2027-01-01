# 효창공원 GLB: python3 build.py 출력폴더 → ground(공원 땅) · stadium(효창운동장) · museum(백범김구기념관) · memorial(묘역·의열사·동상) · forest(나무)
import sys; from kit import *
ONLY = sys.argv[2].split(',') if len(sys.argv) > 2 else ['park', 'stadium', 'museum', 'memorial']
for n in ONLY: exec(compile(open(os.path.join(HERE, n + '.py'), encoding='utf8').read().replace('from kit import *', ''), n + '.py', 'exec'))
O = sys.argv[1]; os.makedirs(O, exist_ok=True)
for n, m in (('ground', M), ('stadium', B), ('museum', G), ('memorial', H_), ('forest', F_)):
    if m.D: m.write(f'{O}/{n}.glb')

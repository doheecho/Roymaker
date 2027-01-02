# main과 부딪쳤을 때: git merge 도중 map_data.js를 main(옮기기 전) 것으로 받고 도심 이동을 다시 입힌다
#   git checkout --theirs map_data.js && python3 tools/warp_downtown/reapply.py   (HEAD = 도심을 이미 옮긴 판)
import re, subprocess, os; H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(H + '/../..'); p = R + '/map_data.js'
subprocess.run(['python3', H + '/mapdata.py'], env={**os.environ, 'MAP_ONLY': '1'}, check=True)
mine = subprocess.run(['git', '-C', R, 'show', 'HEAD:map_data.js'], capture_output=True, check=True).stdout.decode('utf8'); S = open(p, encoding='utf8', newline='').read()
V = {m[1]: m[2] for m in re.finditer(r'\n  \{ id: (\d+), [^\n]*?ver: "(d[12])"', mine)}      # 꼭짓점을 고친 모델의 버전
S = re.sub(r'\n  \{ id: (\d+), name[^\n]*model[^\n]*', lambda m: re.sub(r'(model: "[^"]+")', rf'\1, ver: "{V[m[1]]}"', re.sub(r', ver: "\w+"', '', m[0]), count=1) if m[1] in V else m[0], S)
for n in ('서울역앞 13', '서울역앞 14', '서울역앞 채움 남대문시장'):                                  # namdaemun.py가 손본 구역
    g = lambda s: re.search(rf'\n  \{{ name: "{n}"[^\n]*', s); S = S.replace(g(S)[0], g(mine)[0] if g(mine) else '')
i = S.index('\n', S.index('export const PARKS = [')); S = S[:i] + re.search(r'\n  \{ id: 4690, [^\n]*', mine)[0] + S[i:]; open(p, 'w', encoding='utf8', newline='').write(S); print('버전', len(V))

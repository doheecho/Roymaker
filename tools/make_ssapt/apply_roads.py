# 단지 서쪽 길(청구로1길 어귀)을 스카이뷰 자리로 옮긴다. 예전에는 청구로와 만나는 곳이 실제보다 동쪽으로 20m쯤 밀려 있었다.
# 한 번만 돌리면 된다(다시 돌려도 됨). 이 뒤에 게임 땅 높이를 natural.json으로 뽑는다(probe.cjs)
import re, os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../'); p = ROOT + 'map_data.js'; s = open(p, encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; tag = '// [신당삼성]'
J, M, W = '[-974.9, -871.6]', '[-1004.5, -785.6]', '[-1050.8, -683.7]'
i = s.index('export const ROAD_SEGMENTS = ['); e = s.index(nl + '];', i); L = s[i:e].split(nl); o = []; n = 0
for l in L:
    if tag in l: continue
    if 'a: [-1050.8, -683.7], b: [-942.4, -896]' in l: n += 1; continue
    if 'a: [-942.4, -896]' in l and 'crosswalkA' not in l: l = re.sub(r'crosswalkB', 'crosswalkA: false, signalA: false, crosswalkB', l, count=1); n += 1      # 이제 갈림길이 아니다
    if 'b: [-974.9, -871.6]' in l: l = l.replace('crosswalkB: false, ', '').replace(', signalB: false', ''); n += 1                                     # 새 갈림길: 서쪽은 횡단보도 있음(실제와 같음)
    if 'a: [-974.9, -871.6]' in l: l = re.sub(r', (crosswalk|signal)B: false', '', l).replace('signalA: false', 'signalA: false, crosswalkB: false, signalB: false') if 'crosswalkB: false' in l else l
    o.append(l)
if not o[-1].rstrip().endswith((',', '[')) and '//' not in o[-1]: o[-1] += ','
o += [f'  {{ a: {J}, b: {M}, width: 15, curve: [-987.6, -828.5], sidewalk: 5, lanes: 2, crosswalkB: false, signalB: false }}, {tag} 청구로1길 어귀', f'  {{ a: {M}, b: {W}, width: 15, curve: [-1025, -734], sidewalk: 5, lanes: 2, crosswalkA: false, signalA: false }}, {tag} 청구로1길 어귀']
s = s[:i] + nl.join(o) + s[e:]; s = re.sub(r'  \{ x: -975\.6, z: -871\.1 \},[^\n]*\n', '', s); open(p, 'w', encoding='utf8', newline='').write(s); print('고친 줄', n)

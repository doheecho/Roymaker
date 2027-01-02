# 이동량이 자리마다 조금씩 다른 청계천 산책로·광장·다리 모델만 꼭짓점을 옮겨 다시 쓴다(나머지 구역 모델은 map_data.js의 자리만 바꾼다). 한 번만 돌린다
# NODE_DIR=노드폴더 python3 models.py   — map_data.js의 x, z는 mapdata.py가 이미 U(x, z)만큼 옮겨 둔 것을 쓴다
import sys, os, re, json, subprocess, shutil; from field import *
R_ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..')); ND = os.environ['NODE_DIR']; S = open(R_ + '/map_data.js', encoding='utf8', newline='').read(); ids = json.load(open('/tmp/downtown_ids.json')); Q = 4.; GX, GZ = np.arange(-6420, -4000, Q), np.arange(-2760, -2200, Q); a, b = U(*np.meshgrid(GX, GZ)); np.stack([a, b]).astype('<f4').tofile('/tmp/warp_dt.bin'); jobs = []
for l in S.split('\n'):
    m = re.search(r'id: (\d+), .*?\bx: (-?[\d.]+), z: (-?[\d.]+), .*?model: "(models/place_청계(?:천|광장)[^"]*)"', l)
    if not m or m[1] not in ids or 'ver: "d1"' in l: continue
    d = ids[m[1]]; s = re.search(r'scaleRatio: ([\d.]+)', l); r = re.search(r'rotationDeg: (-?[\d.]+)', l); x, z = float(m[2]), float(m[3]); f = os.path.basename(m[4])
    jobs.append({'in': f'{R_}/{m[4]}', 'out': f'/tmp/dtout/{f}', 'x': x - d[0], 'z': z - d[1], 's': float(s[1]) if s else 1, 'rot': float(r[1]) if r else 0, 'nx': x, 'nz': z}); n = re.sub(r', ver: "[^"]*"', '', l); n = re.sub(r'(model: "[^"]+")', r'\1, ver: "d1"', n, count=1); S = S.replace(l, n)
os.makedirs('/tmp/dtout', exist_ok=True); json.dump(dict(grid=dict(file='/tmp/warp_dt.bin', x0=float(GX[0]), z0=float(GZ[0]), q=Q, nx=len(GX), nz=len(GZ)), jobs=jobs), open('/tmp/dt_jobs.json', 'w')); shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'glb.mjs'), ND + '/_w.mjs'); subprocess.run(['node', '_w.mjs', '/tmp/dt_jobs.json'], cwd=ND, check=True); os.remove(ND + '/_w.mjs')
for j in jobs: shutil.copy(j['out'], j['in'])
open(R_ + '/map_data.js', 'w', encoding='utf8', newline='').write(S); print(len(jobs))

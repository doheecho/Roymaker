# 자리마다 이동량이 조금씩 다른 긴 모델(청계천 산책로)은 꼭짓점을 옮겨 다시 쓴다. NODE_DIR=노드폴더 python3 models.py (한 번만)
import sys, subprocess, shutil; from solve_field import *
ND = os.environ['NODE_DIR']; S = open(ROOT + '/map_data.js', encoding='utf8', newline='').read(); mv = json.load(open(W_ + 'moved.json')); Q = 6.; GX, GZ = np.arange(-5700, 4300, Q), np.arange(-3500, 300, Q); gx, gz = np.meshgrid(GX, GZ); u, v = gx.ravel(), gz.ravel(); a, b = np.concatenate([np.stack(U1(u[i:i + 200000], v[i:i + 200000])) for i in range(0, len(u), 200000)], 1); np.stack([a, b]).astype('<f4').tofile('/tmp/warp_vw.bin'); jobs = []; os.makedirs('/tmp/vwout', exist_ok=True)
for h in HU:
    if not 1203 <= h['id'] <= 1226: continue
    d = mv.get(str(h['id']), (0, 0)); f = os.path.basename(h['model']); l = next(l for l in S.split('\n') if re.match(rf"\s*\{{ id: {h['id']}, ", l)); q = re.search(r'\bx: (-?[\d.]+), z: (-?[\d.]+)', l); n = re.sub(r', ver: "[^"]*"', '', l); n = re.sub(r'(model: "[^"]+")', r'\1, ver: "v1"', n, count=1); S = S.replace(l, n)
    jobs.append({'in': f"{ROOT}/{h['model']}", 'out': f'/tmp/vwout/{f}', 'x': h['x'], 'z': h['z'], 's': h['s'], 'rot': h['rot'] or 0, 'nx': float(q[1]), 'nz': float(q[2])})
json.dump(dict(grid=dict(file='/tmp/warp_vw.bin', x0=float(GX[0]), z0=float(GZ[0]), q=Q, nx=len(GX), nz=len(GZ)), jobs=jobs), open('/tmp/vw_jobs.json', 'w')); shutil.copy(ROOT + '/tools/warp_downtown/glb.mjs', ND + '/_w.mjs'); subprocess.run(['node', '_w.mjs', '/tmp/vw_jobs.json'], cwd=ND, check=True); os.remove(ND + '/_w.mjs')
for j in jobs: shutil.copy(j['out'], j['in'])
open(ROOT + '/map_data.js', 'w', encoding='utf8', newline='').write(S); print(len(jobs))

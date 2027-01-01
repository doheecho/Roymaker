# 모델 옮기기: python3 models.py 새모델폴더 — 땅·상가·간판 GLB는 꼭짓점을 옮겨 새로 쓰고, 동은 자리만. 결과(장소 번호 → 새 x, z, ver)는 places.json
import sys, subprocess, shutil; from field import *; from field import _A, _B
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..')); OUT = sys.argv[1]; ND = os.environ['NODE_DIR']; HU = os.environ['HULLS']; VER = 'w1'
os.makedirs(OUT, exist_ok=True); H = json.load(open(HU)); R = {i: (h, d) for i, h, d in rigids()}; pl = {}; jobs = []
np.stack([_A, _B]).astype('<f4').tofile('/tmp/warp.bin')
SIGN = ('간판',)
for p in H:
    if 4200 <= p['id'] <= 4325: continue                    # 힐스테이트는 tools/make_hillstate가 다시 놓는다
    if p['id'] in R: d = R[p['id']][1]; (abs(d[0]) + abs(d[1]) > .05) and pl.__setitem__(p['id'], [round(p['x'] + d[0], 1), round(p['z'] + d[1], 1), None]); continue
    h = np.array(p['hull']); gx, gz = np.meshgrid(np.arange(h[:, 0].min(), h[:, 0].max() + 4, 4), np.arange(h[:, 1].min(), h[:, 1].max() + 4, 4)); k = shapely.contains_xy(Polygon(h).buffer(2), gx, gz); a, b = UV(gx, gz)
    if np.hypot(a, b)[k].max(initial=0) < .3: continue
    c = UV(p['x'], p['z']); nx, nz = round(p['x'] + float(c[0][0]), 1), round(p['z'] + float(c[1][0]), 1); f = os.path.basename(p['model']); j = {'in': f"{ROOT}/{p['model']}", 'out': f'{OUT}/{f}', 'x': p['x'], 'z': p['z'], 's': p['s'], 'rot': p['rot'] or 0, 'nx': nx, 'nz': nz}
    if any(s in f for s in SIGN): j['rigid'] = [[list(map(list, h_.exterior.coords[:-1])), d] for h_, d in R.values()]
    jobs.append(j); pl[p['id']] = [nx, nz, VER]
json.dump(pl, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'places.json'), 'w')); json.dump(dict(grid=dict(file='/tmp/warp.bin', x0=float(GX[0]), z0=float(GZ[0]), q=Q, nx=len(GX), nz=len(GZ)), jobs=jobs), open('/tmp/warp_jobs.json', 'w'))
shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'glb.mjs'), ND + '/_w.mjs'); subprocess.run(['node', '_w.mjs', '/tmp/warp_jobs.json'], cwd=ND, check=True); os.remove(ND + '/_w.mjs')

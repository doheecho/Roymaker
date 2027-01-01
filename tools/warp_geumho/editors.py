# 간판 편집기 HTML 안의 간판·배경 모형과 카메라 자리를 새 자리로 옮긴다(한 번만 돌린다): NODE_DIR=… HULLS=… python3 editors.py
import sys, math, subprocess, shutil, base64, re; from field import *; from field import _A, _B; from shapely.geometry import Point
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(H, '../..')); ND = os.environ['NODE_DIR']; HU = {p['id']: p for p in json.load(open(os.environ['HULLS']))}; PL = json.load(open(H + '/places.json')); R = list(rigids()); T = '/tmp/warp_ed'; os.makedirs(T, exist_ok=True)
RG = [[list(map(list, h.exterior.coords[:-1])), d] for _, h, d in R]; np.stack([_A, _B]).astype('<f4').tofile('/tmp/warp.bin'); jobs = []; docs = {}
for f, i in (('byeoksan', 798), ('hiriver', 1011), ('samsung', 3775), ('sforest', 4453)):
    p = f'{ROOT}/{f}_sign_editor.html'; h = open(p, encoding='utf8').read(); o = HU[i]; nx, nz = PL[str(i)][:2]; docs[f] = [p, h, o, nx, nz]
    for k in ('ctx', 'glb'):
        m = re.search(rf'<script type="text/plain" id="{k}">([^<]*)</script>', h); open(f'{T}/{f}_{k}.glb', 'wb').write(base64.b64decode(m[1].strip())); jobs.append({'in': f'{T}/{f}_{k}.glb', 'out': f'{T}/{f}_{k}_n.glb', 'x': o['x'], 'z': o['z'], 's': o['s'], 'rot': 0, 'nx': nx, 'nz': nz, 'rigid': RG, 'mixed': k == 'ctx'})
json.dump(dict(grid=dict(file='/tmp/warp.bin', x0=float(GX[0]), z0=float(GZ[0]), q=Q, nx=len(GX), nz=len(GZ)), jobs=jobs), open('/tmp/warp_jobs.json', 'w')); shutil.copy(H + '/glb.mjs', ND + '/_w.mjs'); subprocess.run(['node', '_w.mjs', '/tmp/warp_jobs.json'], cwd=ND, check=True); os.remove(ND + '/_w.mjs')
def disp(x, z):
    q = Point(x, z); d, v = min(((h.distance(q), d) for _, h, d in R), key=lambda t: t[0]); return v if d < 5 else [float(np.ravel(a)[0]) for a in UV(x, z)]
for f, (p, h, o, nx, nz) in docs.items():
    for k in ('ctx', 'glb'): b = base64.b64encode(open(f'{T}/{f}_{k}_n.glb', 'rb').read()).decode(); h = re.sub(rf'(<script type="text/plain" id="{k}">)[^<]*(</script>)', lambda m: m[1] + b + m[2], h, count=1)
    m = re.search(r'(<script type="application/json" id="slots">)(.*?)(</script>)', h, re.S); J = json.loads(m[2].replace('<\\/', '</')); s = o['s']; mv = []
    for q in J.get('slots', J).values():
        for a in q['at']: x, z = o['x'] + a[0] * s, o['z'] + a[2] * s; d = disp(x, z); mv.append(math.hypot(*d)); a[0] = round((x + d[0] - nx) / s, 2); a[2] = round((z + d[1] - nz) / s, 2)
    h = h[:m.start(2)] + json.dumps(J, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + h[m.end(2):]; open(p, 'w', encoding='utf8').write(h); print(f, '간판 자리', len(mv), '이동', round(min(mv), 1), '~', round(max(mv), 1), len(h) // 1024, 'KB')

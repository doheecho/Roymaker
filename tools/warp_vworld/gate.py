# 힐스테이트 서울숲리버 정문: 문주를 실제 자리·방향으로, 문길 바닥·땅 높이·안길을 거기에 맞춰 굽힌다(단지 GLB 1개와 땅 자료만 바뀐다)
import sys, os, re, json, gzip, base64, subprocess, shutil, numpy as np; from scipy.interpolate import RBFInterpolator; from scipy.ndimage import map_coordinates
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(H + '/../..'); W_ = '/home/claude/w/'; ND = os.environ['NODE_DIR']
C0, C1, A0, A1 = np.array((419.1, 1182.6)), np.array((425.4, 1166.)), np.radians(8.68), np.radians(16.8)      # 문 가운데, 들어가는 방향(+z에서 +x 쪽으로)
ax = lambda a: (np.array((np.cos(a), -np.sin(a))), np.array((np.sin(a), np.cos(a)))); l0, u0 = ax(A0); l1, u1 = ax(A1)
S0 = [C0 + l0 * a + u0 * b for a in (-15, -7, 0, 7, 13) for b in (-6, 0, 6)]; S1 = [C1 + l1 * a + u1 * b for a in (-15, -7, 0, 7, 13) for b in (-6, 0, 6)]      # 문 바닥판은 통째로 돌린다
PT = [((408.7, 1146.7), (416.3, 1142.8)), ((418.4, 1194.), (424.4, 1180.5)), ((418.2, 1206.5), (424.3, 1197)), ((415.8, 1219.5), (419.8, 1215)), ((410.8, 1231.6), (411.6, 1231)), ((402.5, 1242), (402.5, 1242))]
def side(p, q, w): return [(tuple(np.add(p, (w * s, 0))), tuple(np.add(q, (w * s, 0)))) for s in (-1, 0, 1)]
PR = [(a, b) for p, q in PT for a, b in side(p, q, 8)] + list(zip(map(tuple, S0), map(tuple, S1))); HU = {h['id']: h['hull'] for h in json.load(open(W_ + 'hulls.json'))}; ZR = []
for i in (4325, 4311, 4312, 4302):
    h = np.array(HU[i], float); ZR += [tuple(a + (b - a) * t) for a, b in zip(h, np.roll(h, -1, 0)) for t in (0, .5)]
ZR += [(x, z) for x in range(340, 521, 15) for z in (1090, 1105, 1262, 1280, 1300)] + [(x, z) for z in range(1090, 1300, 15) for x in (340, 355, 370, 500, 515)] + [(385, z) for z in range(1120, 1260, 15)] + [(470, z) for z in range(1120, 1260, 15)]
src = np.array([p for p, _ in PR] + ZR, float); d = np.array([np.subtract(q, p) for p, q in PR] + [(0, 0)] * len(ZR), float); _, k = np.unique(src.round(1), axis=0, return_index=True); RB = RBFInterpolator(src[k], d[k], kernel='linear', smoothing=12)
X0, Z0, Q = 330, 1080, 1.; GX, GZ = np.arange(X0, 530, Q), np.arange(Z0, 1310, Q); gx, gz = np.meshgrid(GX, GZ); D = RB(np.c_[gx.ravel(), gz.ravel()]).reshape(*gx.shape, 2); e = np.minimum.reduce([gx - X0, GX[-1] - gx, gz - Z0, GZ[-1] - gz]); D *= np.clip(e / 12, 0, 1)[..., None]; J = (1 + np.gradient(D[..., 0], axis=1)) * (1 + np.gradient(D[..., 1], axis=0)) - np.gradient(D[..., 0], axis=0) * np.gradient(D[..., 1], axis=1); print('접힘 검사(0보다 커야 함)', J.min().round(2), [(float(gx.ravel()[q]), float(gz.ravel()[q])) for q in np.argsort(J.ravel())[:3]], int((J < .05).sum()), '최대 이동', np.hypot(D[..., 0], D[..., 1]).max().round(1))
def U(x, z): c = np.array([(np.asarray(z) - Z0) / Q, (np.asarray(x) - X0) / Q]); return tuple(map_coordinates(D[..., i], c, order=1, mode='nearest') for i in (0, 1))
def inv(x, z):
    a, b = np.array(x, float), np.array(z, float)
    for _ in range(40): u, v = U(a, b); a, b = .5 * a + .5 * (x - u), .5 * b + .5 * (z - v)
    return a, b
if __name__ == '__main__':
    np.stack([D[..., 0], D[..., 1]]).astype('<f4').tofile('/tmp/gate.bin'); f = 'place_힐스테이트서울숲리버단지.glb'; mp = open(ROOT + '/map_data.js', encoding='utf8', newline='').read()
    subprocess.run(['git', '-C', ROOT, 'checkout', os.environ.get('OLD_REV', 'c1a388e'), '--', f'models/{f}', 'hillstate_ground_data.js'], check=True)
    json.dump(dict(grid=dict(file='/tmp/gate.bin', x0=X0, z0=Z0, q=Q, nx=len(GX), nz=len(GZ)), jobs=[{'in': f'{ROOT}/models/{f}', 'out': '/tmp/gate.glb', 'x': 290, 'z': 1380, 's': 1.55, 'rot': 0, 'nx': 290, 'nz': 1380}]), open('/tmp/gate.json', 'w')); shutil.copy(ROOT + '/tools/warp_downtown/glb.mjs', ND + '/_g.mjs'); subprocess.run(['node', '_g.mjs', '/tmp/gate.json'], cwd=ND, check=True); os.remove(ND + '/_g.mjs'); shutil.copy('/tmp/gate.glb', f'{ROOT}/models/{f}')
    # 땅 높이 격자
    t = open(ROOT + '/hillstate_ground_data.js', encoding='utf8').read(); m = re.search(r'(export const HILLSTATE_GROUND = )(\{.*?\})(;?\s*\n)', t, re.S); G = json.loads(m[2]); un = lambda s: gzip.decompress(base64.b64decode(s)); pk = lambda b: base64.b64encode(gzip.compress(b, 9, mtime=0)).decode(); tx, tz, s = G['fit']
    def warp(key, box, kind, glob):
        x0, z0, q, nx, nz = box; x = (np.arange(nx) * q + x0) * (1 if glob else s) + (0 if glob else tx); z = (np.arange(nz) * q + z0) * (1 if glob else s) + (0 if glob else tz); xx, zz = np.meshgrid(x, z); k = (xx > X0) & (xx < GX[-1]) & (zz > Z0) & (zz < GZ[-1]); raw = un(G[key])
        if kind == 'h': A = np.cumsum(np.frombuffer(raw, '<i2').reshape(nz, nx).astype(np.int32), 1).astype(float)
        elif kind == 'b': A = np.unpackbits(np.frombuffer(raw, np.uint8))[:nx * nz].reshape(nz, nx).astype(float)
        else: A = np.frombuffer(raw, np.uint8).reshape(nz, nx).astype(float)
        a, b = inv(xx[k], zz[k]); c = np.array([((b if glob else (b - tz) / s) - z0) / q, ((a if glob else (a - tx) / s) - x0) / q]); moved = np.hypot(a - xx[k], b - zz[k]) > .05; v = map_coordinates(A, c, order=0 if kind == 'b' else 1, mode='nearest'); w = A[k]; w[moved] = v[moved]; A[k] = w; print(key, '바뀐 칸', int(moved.sum()))
        if kind == 'h': I = np.round(A).astype(np.int32); G[key] = pk(np.hstack([I[:, :1], np.diff(I, axis=1)]).astype('<i2').tobytes())
        elif kind == 'b': G[key] = pk(np.packbits(A.astype(np.uint8).ravel()).tobytes())
        else: G[key] = pk(np.round(A).astype(np.uint8).tobytes())
    for k_ in 'FM': warp(k_, G['i'], 'b', False)
    for k_ in 'IJ': warp(k_, G['i'], 'h', False)
    print(len(un(G['O'])), len(un(G['W'])), G['o'])
    E_ = np.array(G['edge']); a, b = U(E_[:, 0] * s + tx, E_[:, 1] * s + tz); G['edge'] = [[round(float(x + u / s), 2), round(float(z + v / s), 2)] for (x, z), u, v in zip(E_, a, b)]
    open(ROOT + '/hillstate_ground_data.js', 'w', encoding='utf8').write(t[:m.start(2)] + json.dumps(G, separators=(',', ':')) + t[m.end(2):])
    # 독서당로 마디(정문 앞)를 새 문길 앞으로: 둘째 토막을 없애고 앞뒤 토막을 늘이고 줄인다
    a3, c3, b3 = np.array((406.4, 1116.9)), np.array((424.3, 1106.9)), np.array((444.1, 1093.8)); t3 = .115; JN = a3 * (1 - t3) ** 2 + 2 * c3 * t3 * (1 - t3) + b3 * t3 ** 2; c3n = c3 * (1 - t3) + b3 * t3; a1 = np.array((372.2, 1131.)); tt = .6; c1 = (np.array((397.6, 1121.4)) - a1 * (1 - tt) ** 2 - JN * tt ** 2) / (2 * tt * (1 - tt)); q2 = lambda v: f'[{v[0]:.1f}, {v[1]:.1f}]'; old = ['a: [372.2, 1131], b: [397.6, 1121.4], width: 30, curve: [385.3, 1127.4]', 'a: [397.6, 1121.4], b: [406.4, 1116.9]', 'a: [406.4, 1116.9], b: [444.1, 1093.8], width: 30, curve: [424.3, 1106.9]']
    if old[1] in mp: assert all(mp.count(o) == 1 for o in old); mp = mp.replace(old[0], f'a: [372.2, 1131], b: {q2(JN)}, width: 30, curve: {q2(c1)}').replace(old[2], f'a: {q2(JN)}, b: [444.1, 1093.8], width: 30, curve: {q2(c3n)}'); mp = '\n'.join(l for l in mp.split('\n') if old[1] not in l); print('접힘 없음, 마디', q2(JN), q2(c1))
    L = []
    for l in mp.split('\n'):
        if re.match(r'\s*\{ id: 4317,', l): l = re.sub(r'x: [-\d.]+, z: [-\d.]+', f'x: {C1[0]:g}, z: {C1[1]:g}', l, count=1); l = re.sub(r'rotationDeg: [-\d.]+', 'rotationDeg: -4.2', l)
        elif re.match(r'\s*\{ id: 4200,', l): l = re.sub(r'ver: "[^"]*"', 'ver: "v1"', l)
        elif '[힐스테이트] 정문(독서당로)' in l: l = re.sub(r'a: \[[^\]]*\], b: \[[^\]]*\]', f'a: {q2(JN)}, b: [416.3, 1142.8]', l)
        L.append(l)
    open(ROOT + '/map_data.js', 'w', encoding='utf8', newline='').write('\n'.join(L)); tl = open(ROOT + '/town_lanes.js', encoding='utf8', newline='').read().split('\n')
    def mv(m): x, z = float(m[1]), float(m[2]); u, v = U([x], [z]); return f'[{x + u[0]:.1f}, {z + v[0]:.1f}]'
    open(ROOT + '/town_lanes.js', 'w', encoding='utf8', newline='').write('\n'.join(re.sub(r'\[(-?[\d.]+), (-?[\d.]+)\]', mv, l) if 'town: "hillstate"' in l else l for l in tl))

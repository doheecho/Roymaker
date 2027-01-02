# 숭례문 둘레 마무리: 외따로 남은 조각 빼기(모델·땅 자료), 빈 구역 고치기. mapdata.py·ground.py 뒤에 한 번만 돌린다. NODE_DIR=노드폴더
import sys, os, re, json, gzip, base64, subprocess, shutil; from field import *
H = os.path.dirname(os.path.abspath(__file__)); R_ = os.path.abspath(H + '/../..'); ND = os.environ['NODE_DIR']; p = R_ + '/map_data.js'; S = open(p, encoding='utf8', newline='').read()
POLY = [(-6622, -1100), (-6480, -1100), (-6480, -900), (-6540, -795), (-6606, -795), (-6634, -850), (-6636, -900)]; jobs = []
for i, f in ((3963, '숭례문남쪽'), (3967, '간판')):
    l = re.search(rf'\n  \{{ id: {i}, [^\n]*', S)[0]; q = re.search(r'\bx: (-?[\d.]+), z: (-?[\d.]+)', l); m = f'{R_}/models/place_서울역앞_{f}.glb'; jobs.append({'in': m, 'out': f'/tmp/cut_{i}.glb', 'x': float(q[1]), 'z': float(q[2]), 's': 1.56}); S = S.replace(l, re.sub(r'ver: "\w+"', 'ver: "d2"', l))
json.dump({'poly': POLY, 'jobs': jobs}, open('/tmp/cut.json', 'w')); shutil.copy(H + '/cut.mjs', ND + '/_c.mjs'); subprocess.run(['node', '_c.mjs', '/tmp/cut.json'], cwd=ND, check=True); os.remove(ND + '/_c.mjs')
for j in jobs: shutil.copy(j['out'], j['in'])
g = R_ + '/seoulstation_ground_data.js'; s = open(g, encoding='utf8', newline='').read(); m = re.search(r'export const \w+ = (\{.*\});?', s); d = json.loads(m[1]); tx, tz, k = d['fit']; t0, s0, c, nx, nz = d['m']; gx, gz = np.meshgrid(tx + k * (t0 + c * np.arange(nx)), tz + k * (s0 + c * np.arange(nz))); C_ = shapely.contains_xy(Polygon(POLY).buffer(2), gx, gz)
for a in 'FM': B = np.unpackbits(np.frombuffer(gzip.decompress(base64.b64decode(d[a])), np.uint8))[:nx * nz].reshape(nz, nx).astype(bool); print(a, '지운 칸', int((B & C_).sum())); B &= ~C_; d[a] = base64.b64encode(gzip.compress(np.packbits(B.astype(np.uint8).ravel()).tobytes(), 9, mtime=0)).decode()
def drop(r): P = [(tx + k * t, tz + k * q) for t, q in r]; return Polygon(POLY).buffer(3).contains(Polygon(P).buffer(0))
if 'rings' in d: n = len(d['rings']); d['rings'] = [r for r in d['rings'] if len(r) < 3 or not drop(r)]; print('고리', n, '→', len(d['rings']))
open(g, 'w', encoding='utf8', newline='').write(s[:m.start(1)] + json.dumps(d, separators=(',', ':')) + s[m.end(1):])
def zone(name, f):
    global S
    l = re.search(rf'\n  \{{ name: "{name}"[^\n]*', S)[0]; S = S.replace(l, f(l))
pt = lambda P: 'pts: [' + ', '.join(f'[{x:g}, {z:g}]' for x, z in P) + ']'
zone('서울역앞 13', lambda l: '')
def z14(l): P = [tuple(map(float, q)) for q in re.findall(r'\[(-?[\d.]+), (-?[\d.]+)\]', l)]; return re.sub(r'pts: \[\[.*\]\]', pt([(round(x - 68.7, 1), round(z - 9.1, 1)) if z < -800 else (x, z) for x, z in P]), l)
zone('서울역앞 14', z14)
zone('서울역앞 채움 남대문시장', lambda l: re.sub(r'pts: \[\[.*\]\]', pt([(-6606, -1024), (-6530, -1054), (-6462, -1082), (-6454.8, -992), (-6458.9, -606.9), (-6551.3, -565.5), (-6576.8, -634.8), (-6589.7, -678.1), (-6618.3, -778.2), (-6630, -850), (-6631, -900)]), l))
i = S.index('\n', S.index('export const PARKS = [')); S = S[:i] + '\n  { id: 4690, name: "숭례문 남쪽 잔디", pts: [[-6696, -852], [-6742, -800], [-6777, -792], [-6768, -782], [-6720, -786], [-6676, -779], [-6674, -850]] }, // [서울역앞]' + S[i:]
open(p, 'w', encoding='utf8', newline='').write(S)
# 새 도로 위로 넘어온 땅 조각 도려내기(3964 모퉁이·나무, 숭례문 보도 조각)
S = open(p, encoding='utf8', newline='').read(); CL = {3964: ('세종대로서쪽', [[(-6856, -965), (-6790, -965), (-6790, -846), (-6861, -846)]]), 538: ('숭례문', [[(-6678, -893), (-6630, -893), (-6630, -786), (-6674, -786)]])}; jobs = []
for i, (f, po) in CL.items():
    l = re.search(rf'\n  \{{ id: {i}, [^\n]*', S)[0]; q = re.search(r'\bx: (-?[\d.]+), z: (-?[\d.]+)', l); m = f'{R_}/models/place_서울역앞_{f}.glb'; jobs.append({'in': m, 'out': f'/tmp/clip_{i}.glb', 'x': float(q[1]), 'z': float(q[2]), 's': 1.56, 'polys': po}); n_ = re.sub(r', ver: "\w+"', '', l); S = S.replace(l, re.sub(r'(model: "[^"]+")', r'\1, ver: "d2"', n_, count=1))
json.dump({'jobs': jobs}, open('/tmp/clip.json', 'w')); shutil.copy(H + '/clip.mjs', ND + '/_c.mjs'); subprocess.run(['node', '_c.mjs', '/tmp/clip.json'], cwd=ND, check=True); os.remove(ND + '/_c.mjs')
for j in jobs: shutil.copy(j['out'], j['in'])
S = S.replace('[-6768, -782], [-6720, -786], [-6676, -779], [-6674, -850]', '[-6770, -777], [-6720, -776], [-6674, -770], [-6672, -850]').replace('[-6618.3, -778.2], [-6630, -850], [-6631, -900]]', '[-6618.3, -778.2], [-6636, -850], [-6640, -900]]'); open(p, 'w', encoding='utf8', newline='').write(S)

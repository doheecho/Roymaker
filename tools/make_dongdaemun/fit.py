# 기존 GLB(현대시티아울렛·두타몰·밀리오레·굿모닝시티·apm)를 스카이뷰 자리에 맞춘 설정을 만들고 fit.mjs를 돌린다: python3 fit.py 출력폴더   (원본은 git 9cb9621의 models/)
import sys, subprocess; from ground import *; from itertools import product
SRC = os.environ.get('SRC', os.path.join(ROOT, 'models')); OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); NODE = os.environ.get('NODE_DIR', HERE); NODE != HERE and __import__('shutil').copy(os.path.join(HERE, 'fit.mjs'), NODE)
def node(*a): return subprocess.run(['node', os.path.join(NODE, 'fit.mjs'), *a], capture_output=True, text=True, check=True, cwd=NODE).stdout
def rect(P): r = Polygon(shapely.MultiPoint(P).convex_hull).minimum_rotated_rectangle; return np.array(r.exterior.coords[:4])
def match(sr, tg, old):                                   # 옛 배치 방향을 기준으로 네 모서리 짝짓기
    c, s = cos(radians(old)), sin(radians(old)); r = np.c_[sr[:, 0] * c + sr[:, 1] * s, -sr[:, 0] * s + sr[:, 1] * c]; r = r - r.mean(0); t = tg - tg.mean(0); best = min((sum(np.hypot(*(r[i] - t[(k + d * i) % 4])) for i in range(4)), k, d) for k in range(4) for d in (1, -1)); return np.array([tg[(best[1] + best[2] * i) % 4] for i in range(4)])
def aff(s, t): A = np.c_[s, np.ones(len(s))]; x = np.linalg.lstsq(A, t[:, 0], rcond=None)[0]; z = np.linalg.lstsq(A, t[:, 1], rcond=None)[0]; return [*map(float, x), *map(float, z)]
def quadE(k): return np.array(Polygon(B[k]).minimum_rotated_rectangle.exterior.coords[:4]) if isinstance(k, str) else np.array(D_(*k))
CFG = [
 dict(name='현대시티아울렛', src='동현아', at=(1238, 445), y='hy', old=-4, groups=[dict(inc='/L1_|/L2_|Gate1_|Sign_Gate1', ref='T1_Core', to='hy', sy=1.14)]),
 dict(name='두타몰밀리오레', src='두타몰', at=(1430, 470), y='dt', old=-5.1, groups=[dict(inc='/NW_|Sign_DOOTACOM|Sign_NW', ref='NW_Body', to=[(1448, 322), (1527, 320), (1529, 386), (1449, 388)], sy=.95), dict(inc='/Tower_|Sign_DOOSAN', ref='Tower_Corner', to=[(1394, 388), (1458, 386), (1460, 502), (1400, 504)], sy=.95), dict(inc='/Pod_(1F|2F6F|7F10F|RearCan|WestBay|WSlit|WLouv)', ref='Pod_2F6F', to='dt', sy=.95), dict(inc='/Mig_|Sign_Mig_', ref='Mig_Podium', to='mg', sy=.95)]),
 dict(name='굿모닝시티', src='굿모닝시티', at=(1190, 930), y='gd', old=-5.1, groups=[dict(inc='/L[1-4]_', exc='Sign_West_Parking', pts='gd', sy=1.0)]),
 dict(name='헬로apm', src='동대문apm', at=(1315, 775), y='ap', old=-5.1, groups=[dict(inc='/APM_|/L1_', ref='APM_2F7F_Core', to='ap', sy=1.08), dict(inc='/OY_', ref='OY_MainBody', to='oy', sy=1.0)])]
PL = {}
for c in CFG:
    f = os.path.join(SRC, f"place_{c['src']}.glb"); ref = [g.get('ref') or 'Main_RoofSlab' for g in c['groups']]
    V = json.loads(node('verts', f, ','.join(ref))); o = D(*c['at'])
    for g in c['groups']:
        if g.get('pts'):
            P = np.array(V['Main_RoofSlab'])[:, [0, 2]]; h = np.array(shapely.MultiPoint(P).convex_hull.exterior.coords); s = np.array([h[h[:, 1].argmin()], h[h[:, 0].argmax()], h[h[:, 0].argmin()], (28.6, 6.8), (-21.3, 46.5)]); t = np.array(D_((1188, 812), (1284, 858), (1098, 985), (1220, 963), (1140, 1027)))
        else:
            k = g['ref'] if g['ref'] in V else next((q for q in V if q.startswith('OY')), None)
            if not k: print('없음', g['ref']); continue
            s = rect(np.array(V[k])[:, [0, 2]]); t = match(s, quadE(g['to']), c['old'])
        m = aff(s, (t - np.array(o)) / S); g['m'] = m; r = np.array(m).reshape(2, 3); e = s @ r[:, :2].T + r[:, 2] - (t - np.array(o)) / S; print(c['name'], g.get('ref'), '비율', np.round(np.linalg.svd(r[:, :2])[1], 2), 'det', round(float(np.linalg.det(r[:, :2])), 2), '오차', np.round(np.abs(e).max(), 1))
    c['groups'] = [g for g in c['groups'] if 'm' in g]; j = os.path.join(OUT, c['name'] + '.json'); json.dump({**c, 'src': f}, open(j, 'w'), ensure_ascii=False); print(node('apply', j, os.path.join(OUT, c['name'] + '.glb'))); PL[c['name']] = [round(o[0], 1), BY[c['y']], round(o[1], 1)]
json.dump(PL, open(os.path.join(HERE, 'fit_places.json'), 'w'), ensure_ascii=False)

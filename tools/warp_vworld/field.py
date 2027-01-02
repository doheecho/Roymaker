# 구역은 통째로, 사이는 거리로 섞는 이동장 U0(옛 raw) → (dx, dz). 도로 마디에서 잰 값(pts.json)을 더한 것이 U
import subprocess, json, os, re, sys, numpy as np, shapely, shapely.affinity
from shapely.geometry import Polygon, MultiPolygon, Point
from shapely.ops import unary_union
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(H + '/../..'); sys.path.insert(0, H); from zones import Z, FIX
FIXTAG = {'서울숲', '갈림목', '월드컵경기장', '워커힐', '서숲푸', '응봉동', '응봉네단지', '한남더힐', '옥수동', '옥수동쪽', '강동역', '삼성본관', '시청', '효창공원', '래미안', '힐스테이트', '어린이대공원', '남산공원', '서울역앞', '국립중앙박물관', '불암산', '신당KCC·유보라', '낙산'}
def ground_edges(nm):
    s = subprocess.run(['git', '-C', ROOT, 'show', f"{os.environ.get('OLD_REV', '17d88b8')}:{nm}_ground_data.js"], capture_output=True, check=True).stdout.decode('utf8'); o = []
    for m in re.finditer(r'export const (\w+) = (\{.*?\});?\s*(?=\n|$)', s):
        d = json.loads(m[2]); tx, tz, k = d.get('fit', (0, 0, 1))
        if 'fit' not in d and 'edge' in d: o.append(Polygon(d['edge'])); continue
        for r in [d.get('edge')] + (d.get('rings') or []):
            if r and len(r) > 2: o.append(Polygon([(tx + k * a, tz + k * b) for a, b, *_ in r]).buffer(0))
    return o
def build(hulls, tags):
    zs = []
    for nm, rx, gs, tg, d in [(*z[:4], z[4]) for z in Z] + [(f[0], f[1], f[2], [], (0, 0)) for f in FIX]:
        P = [g for n in gs for g in ground_edges(n)]; ids = []
        for h in hulls:
            n = h['model'].split('/')[-1][6:-4]
            if re.search(rx, n) and not (nm == '벽산~서울숲' and n.startswith('서울숲삼부')) and h['type'] != '지하철역' or h["id"] in (678, 674, 675, 681, 679, 680, 642) and re.search(rx, n): ids.append(h['id']); q = Polygon(h['hull']); (q.area > 1) and P.append(q)
        if nm in ('벽산~서울숲', '옥수', '한남더힐', '도심', '워커힐', '박물관'):        # 꼬리표로 묶인 나머지
            W = {'벽산~서울숲': ('래미안', '힐스테이트', '서숲푸', '응봉네단지', '응봉동', '서울숲'), '옥수': ('옥수동', '옥수동쪽'), '한남더힐': ('한남더힐',), '도심': ('삼성본관', '시청', '서울역앞', '남산공원'), '워커힐': ('워커힐',), '박물관': ('국립중앙박물관',)}[nm]
            for h in hulls:
                if tags.get(h['id']) in W and h['id'] not in ids: ids.append(h['id']); q = Polygon(h['hull']); (q.area > 1) and P.append(q)
        if nm == '도심':
            for h in hulls:
                if '경복궁' in h['model'] or h['id'] in (538, 539, 543, 547, 548, 550, 552, 553, 605, 606, 633, 634, 635, 760, 761, 767, 768, 2800, 1200, 1201, 1202): ids.append(h['id']); P.append(Polygon(h['hull']))
        g = unary_union([p.buffer(0) for p in P if p.area < 3e6]).buffer(3).simplify(2) if P else None; zs.append((nm, g, d, ids))
    return zs
def idw(zs, pts, x, z, p=2.4, e0=12.):
    x, z = np.asarray(x, float).ravel(), np.asarray(z, float).ravel(); q = shapely.points(x, z); num = np.zeros((2, len(x))); den = np.zeros(len(x)); fix = np.full(len(x), -1)
    for i, (nm, g, d, ids) in enumerate(zs):
        r = shapely.distance(g, q); w = (r + e0) ** -p; num += w * np.array(d, float)[:, None]; den += w; fix[(r <= 0) & (fix < 0)] = i
    if len(pts):
        from scipy.spatial import cKDTree
        P = np.array(pts, float); T = cKDTree(P[:, :2]); k = min(24, len(P)); D, I = T.query(np.c_[x, z], k=k); w = (D + 25) ** -p * P[I, 4] if P.shape[1] > 4 else (D + 25) ** -p; num += np.stack([(w * P[I, 2]).sum(1), (w * P[I, 3]).sum(1)]); den += w.sum(1)
    o = num / den
    for i, (nm, g, d, ids) in enumerate(zs): o[:, fix == i] = np.array(d, float)[:, None]
    return o[0], o[1], fix

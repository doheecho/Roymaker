# 땅 높이 자료(namdan_ground_data.js)와 도로·장소·공원·나무를 게임에 넣는다. 다시 돌리면 예전 줄을 지우고 새로 넣는다
import gzip, base64
from ground import *
from scipy.ndimage import minimum_filter
import re
def cm(A): D_ = np.round(A * 100).astype(np.int32); D_ = np.hstack([D_[:, :1], np.diff(D_, axis=1)]); return base64.b64encode(gzip.compress(D_.astype('<i2').tobytes(), 9, mtime=0)).decode()
bits = lambda B: base64.b64encode(gzip.compress(np.packbits(B.astype(np.uint8).ravel()).tobytes(), 9, mtime=0)).decode()
bx = SITE.bounds; Q_ = .75; A0, S0, Tn, Sn = floor(X(bx[0])) - 2, floor(Z(bx[1])) - 2, ceil(X(bx[2])) + 2, ceil(Z(bx[3])) + 2; C2, R2 = int((Tn - A0) / Q_) + 1, int((Sn - S0) / Q_) + 1
px_, pz_ = np.meshgrid((A0 + Q_ * np.arange(C2)) * S + OX, (S0 + Q_ * np.arange(R2)) * S + OZ); BF = shapely.contains_xy(SITE, px_, pz_)
FL = np.zeros(px_.shape); m = shapely.contains_xy(SITE.buffer(6), px_, pz_); FL[m] = gha(px_[m], pz_[m])
_nph = shapely.contains_xy(PH.buffer(4), px_, pz_); BM = shapely.contains_xy(SITE.buffer(-3.2), px_, pz_) | (BF & _nph); OT = np.full(px_.shape, -99.); OT[BF] = outer(px_[BF], pz_[BF]) + .45; BM |= BF & (OT > FL - .6)
_rim = BF & ~shapely.contains_xy(SITE.buffer(-1.1), px_, pz_) & ~_nph; BM &= ~(_rim & (OT - .45 < FL - .1))      # 가장자리 한 뼘은 길 높이 그대로 — 낮추면 보도 바깥 끝이 땅속으로 꺼진다
LO = minimum_filter(np.where(BF, FL, 99), 5) - .6; LO = np.where(LO > 50, FL - .6, LO)
C_ = 2; b = unary_union([r.buf(FALL + 10) for r in ROADS]).bounds; gx, gz = floor(b[0]), floor(b[1]); nc, nr = int((b[2] - gx) / C_) + 3, int((b[3] - gz) / C_) + 3; ox_, oz_ = np.meshgrid(gx + C_ * np.arange(nc), gz + C_ * np.arange(nr)); O, W = [a.reshape(nr, nc) for a in road_ow(ox_.ravel(), oz_.ravel())]
_pp = shapely.contains_xy(PH.buffer(-.5), ox_, oz_); W[_pp] = 0; O = np.where(minimum_filter(-W, 5) < -.001, O, 0)
lowat = lambda x, z: float(LO[int(round(((z - OZ) / S - S0) / Q_)), int(round(((x - OX) / S - A0) / Q_))]); ground_at = lambda x, z: lowat(x, z) if shapely.contains_xy(SITE.buffer(-3.2), x, z) else float(outer(x, z)[0])
if __name__ == '__main__':
    rings = [[[round(X(x), 2), round(Z(y), 2)] for x, y in list(g.exterior.coords)[:-1]] for g in geoms(SITE)]
    o = dict(i=[A0, S0, Q_, C2, R2], m=[A0, S0, Q_, C2, R2], o=[gx, gz, C_, nc, nr], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FL - .45), O=cm(O), W=cm(W), edge=rings[0], rings=rings[1:])
    t = '// 금호파크힐스 남단(신금호공원~119안전센터) 땅 높이 (tools/make_namdan/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 부지 안 I=GLB 바로 밑, J=걷는 바닥. o: 금호로·117동 옆 골목 둘레(raw 2) O=길 높이, W=비중. edge/rings: 부지 둘레\nexport const NAMDAN_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'; open(ROOT + 'namdan_ground_data.js', 'w', encoding='utf8').write(t); print('땅 자료', len(t) // 1024, 'KB')
    s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; tag = '// [금파힐남단]'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
    def edit(name, fn, add):
        global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K = [k for k in (fn(l) for l in L) if k is not None]
        if add and not K[-1].rstrip().endswith((',', '[')) and '//' not in K[-1]: K[-1] += ','
        print(name, len(L), '→', len(K), '+', len(add)); s = s[:i] + nl.join(K + add) + s[e:]
    old = ('{ a: [-400.5, 153.3], b: [-159.1, 228.2]', '{ a: [35.7, 318.1], b: [146.8, 402.9]', '{ a: [7.4, 301.6], b: [9.6, 218.1]', '{ a: [7.4, 301.6], b: [32, 316.2]', '{ a: [35, 224.9], b: [9.6, 218.1]', '{ a: [-159.1, 228.2], b: [-37.1, 278.5]', '{ a: [-37.1, 278.5], b: [7.4, 301.6]')
    rd = [f'  {{ a: {pr(WEST[0])}, b: {pr(WEST[1])}, width: 30, curve: {pr(WEST[2])}, sidewalk: 13, crosswalkB: false, signalB: false }}, {tag} 금호로 서쪽(예전 폭 그대로)']
    for r in ROADS:
        for i, (a, b_, k, w, sw) in enumerate(r.segs):
            jn = lambda p: r is R_G and tuple(p) in (tuple(JN), ) ; last = i == len(r.segs) - 1; f = ''
            for e, p, end in (('A', a, i == 0 and r is R_A), ('B', b_, last and r is R_G)):
                if jn(p) or (end and r is R_G) : continue      # 갈림길: 게임이 횡단보도·신호를 만든다
                f += f', crosswalk{e}: false, signal{e}: false'
            rd.append(f'  {{ a: {pr(a)}, b: {pr(b_)}, width: {w:g}, curve: {pr(k)}, sidewalk: {sw:g}, lanes: {r.lanes if w <= 27 else 6}{f} }}, {tag} {r.name}')
    fixJ = lambda l: re.sub(r'\{ a: \[[-\d.]+, [-\d.]+\], b: \[-38\.8, 336\.9\]', f'{{ a: {pr(JN)}, b: [-38.8, 336.9]', l) if 'b: [-38.8, 336.9]' in l else l
    edit('ROAD_SEGMENTS', lambda l: None if tag in l or any(q in l for q in old) else fixJ(l), rd)
    M_ = dict(school=(19, '금호119'), ); GN = dict(fire='119안전센터', shops='난계로상가', church='성동중앙교회', a117='117동', school='금호고등학교'); ID = dict(school=19, a117=20, fire=21, church=227, shops=267)
    def place(l):
        if tag in l and 'id: 2990' in l: return None
        q = re.match(r'(\s*\{ id: (\d+), name: "[^"]*", floors: \d+, type: "[^"]*", )', l)
        if not q or int(q[2]) not in ID.values(): return stop(l)
        k = next(a for a, v in ID.items() if v == int(q[2])); F = FIT[k]; x, z = round(F['at'][0], 1), round(F['at'][1], 1); return f'{q[1]}x: {r1(F["at"][0])}, z: {r1(F["at"][1])}, y: {round(F["h"] - ground_at(x, z), 2):g}, model: "models/place_남단_{GN[k]}.glb", rotationDeg: 0, scaleRatio: {S:g}, terrain: "baked" }}, {tag}'
    STP = dict([('04651', (-72.1, 243.5)), ('04814', (-120.4, 261.5)), ('04148', (-190.9, 239.1)), ('04602', (75, 336))])
    def stop(l):                                         # 정류장: 좁아진 금호로 보도 위로
        q = re.search(r'stopId: "(\d+)"', l)
        if not q or q[1] not in STP: return l
        p = STP[q[1]]; d = R_G.line.project(Point(p)); c, e = [R_G.line.interpolate(d + v) for v in (0, 1)]; n = np.array((e.y - c.y, c.x - e.x)); sd = 1 if q[1] in ('04651', '04602') else -1; u = np.array((c.x, c.y)) + n * sd * (W1 / 2 + 3); ang = degrees(atan2(e.y - c.y, e.x - c.x)); l = re.sub(r'x: [-\d.]+, z: [-\d.]+(, y: [-\d.]+)?', f'x: {r1(u[0])}, z: {r1(u[1])}', l, count=1); return re.sub(r'rotationDeg: [-\d.]+', f'rotationDeg: {r1(-ang if sd > 0 else 180 - ang)}', l)
    g0 = (OX, OZ); edit('PLACES', place, [f'  {{ id: 2990, name: "", floors: 1, type: "기타", x: {r1(OX)}, z: {r1(OZ)}, y: {round(0 - ground_at(OX, OZ), 2):g}, model: "models/place_남단_블록.glb", rotationDeg: 0, scaleRatio: {S:g}, terrain: "baked" }}, {tag} 신금호공원·금호고·117동·교회·119 땅'])
    ring = lambda g, t_=.8: '[' + ', '.join(pr(v) for v in list(Polygon(g.exterior).simplify(t_).exterior.coords)[:-1]) + ']'
    edit('PARKS', lambda l: f'  {{ id: 2, name: "신금호공원", noPaint: true, pts: {ring(max(geoms(PARK.buffer(-.8)), key=lambda q: q.area))} }}, {tag}' if re.match(r'\s*\{ id: 2,', l) else l, [])
    edit('FILL_ZONES', lambda l: None if tag in l else l, [f'  {{ name: "금호파크힐스 남단", style: "empty", pts: {ring(g)} }}, {tag}' for g in geoms(SITE, 300)])
    m = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T = json.loads(m.group(1)); no = unary_union([SITE.buffer(1)] + [r.buf() for r in ROADS]); T2 = [t for t in T if not no.contains(Point(t[:2]))]; print('나무', len(T), len(T2)); s = s[:m.start(1)] + (json.dumps(T2) if len(T) != len(T2) else m.group(1)) + s[m.end(1):]
    i = s.index('export const CROSSWALKS = ['); e = s.index('];', i); K = [l for l in s[i:e].split(nl)[1:] if l.strip() and tag not in l]; c1 = R_G.line.interpolate(R_G.line.project(Point(-212, 232))); s = s[:i] + nl.join(['export const CROSSWALKS = ['] + K + [f'  {{ x: {r1(c1.x)}, z: {r1(c1.y)} }}, {tag} 신금호공원 앞 금호로', f'  {{ x: 80.4, z: 203.5 }}, {tag} 성동중앙교회 앞 난계로']) + nl + s[e:]
    open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)
